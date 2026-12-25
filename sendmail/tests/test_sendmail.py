import mock
import pytest
from datadog_checks.base import ConfigurationError
from datadog_checks.sendmail import SendmailCheck


def mailqueue_mock():
    return """MSP Queue status...
/var/spool/mqueue-client is empty
Total requests: 0
MTA Queue status...
/var/spool/mqueue is empty
Total requests: 306"""


def empty_mailqueue_mock():
    return "Mail queue is empty\n"


def empty_dual_queue_mock():
    return """MSP Queue status...
/var/spool/mqueue-client is empty
     Total requests: 0
MTA Queue status...
/var/spool/mqueue is empty
     Total requests: 0
"""


def empty_queue_without_totals_mock():
    return """MSP Queue status...
/var/spool/mqueue-client is empty
MTA Queue status...
/var/spool/mqueue is empty
"""


def test_bad_configuration():
    instance = {}
    check = SendmailCheck('sendmail', {}, {})

    with pytest.raises(ConfigurationError):
        check.check(instance)


def test_bad_sendmail_command():
    instance = {'sendmail_command': 'something'}
    check = SendmailCheck('sendmail', {}, {})

    with pytest.raises(ConfigurationError):
        check.check(instance)


def test_queue_output(aggregator):
    check = SendmailCheck('sendmail', {}, {})

    tags = ['test:sendmail']

    with mock.patch('os.path.exists', return_value=True):
        with mock.patch(
            'datadog_checks.sendmail.sendmail.get_subprocess_output', return_value=(mailqueue_mock(), '', 0)
        ):
            check.check({'sendmail_command': '/usr/bin/mailq', 'tags': tags})
            aggregator.assert_metric('sendmail.queue.size', value=306, tags=tags + ['queue:total'])
            aggregator.assert_service_check('sendmail.returns.output', SendmailCheck.OK)


@pytest.mark.parametrize(
    'output,expected',
    [
        (empty_mailqueue_mock(), 0),
        (empty_dual_queue_mock(), 0),
        (empty_queue_without_totals_mock(), 0),
        (mailqueue_mock(), 306),
    ],
)
def test_parse_mail_queue_size(output, expected):
    assert SendmailCheck._parse_mail_queue_size(output) == expected


@pytest.mark.parametrize(
    'command,output',
    [
        ('/usr/bin/mailq', empty_mailqueue_mock()),
        ('/usr/sbin/sendmail', empty_dual_queue_mock()),
    ],
)
def test_empty_queue_check(aggregator, command, output):
    check = SendmailCheck('sendmail', {}, {})
    tags = ['test:sendmail']

    with mock.patch('os.path.exists', return_value=True):
        with mock.patch(
            'datadog_checks.sendmail.sendmail.get_subprocess_output', return_value=(output, '', 0)
        ):
            check.check({'sendmail_command': command, 'tags': tags})
            aggregator.assert_metric('sendmail.queue.size', value=0, tags=tags + ['queue:total'])
            aggregator.assert_service_check('sendmail.returns.output', SendmailCheck.OK)
