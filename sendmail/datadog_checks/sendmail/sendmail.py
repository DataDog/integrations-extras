import os

from datadog_checks.base import AgentCheck, ConfigurationError, is_affirmative
from datadog_checks.base.utils.subprocess_output import get_subprocess_output


class SendmailCheck(AgentCheck):
    SERVICE_CHECK_NAME = 'sendmail.returns.output'

    def check(self, instance):
        (sendmail_command, use_sudo, tags) = self._get_config(instance)

        if not sendmail_command:
            raise ConfigurationError('Please provide the sendmail command in the configuration')

        valid_commands = ["mailq", "sendmail"]

        if not any(cmd in sendmail_command for cmd in valid_commands):
            raise ConfigurationError("{} does not seem to be a valid command".format(sendmail_command))

        try:
            queue_size = self._get_sendmail_stats(sendmail_command, use_sudo)
            self.gauge('sendmail.queue.size', queue_size, tags=tags + ['queue:total'])
            self.log.debug("Sendmail queue size: %s mails", queue_size)
            # Send an OK service check as well
            self.service_check(self.SERVICE_CHECK_NAME, AgentCheck.OK, tags)
        except OSError as e:
            self.log.info("Cannot get sendmail queue info: %s", e)
            self.service_check(self.SERVICE_CHECK_NAME, AgentCheck.CRITICAL, tags, message=str(e))

    def _get_config(self, instance):
        sendmail_command = instance.get('sendmail_command')
        use_sudo = is_affirmative(instance.get('use_sudo', False))
        tags = instance.get('tags', [])

        return sendmail_command, use_sudo, tags

    def _get_sendmail_stats(self, sendmail_command, use_sudo):
        if not os.path.exists(sendmail_command):
            raise Exception('{} does not exist'.format(sendmail_command))

        self.log.debug(sendmail_command)

        # mailq sample output. sendmail output is similar.
        ##
        # MSP Queue status...
        # /var/spool/mqueue-client is empty
        #    Total requests: 0
        # MTA Queue status...
        # /var/spool/mqueue is empty
        #     Total requests: 0

        # if we want to use sendmail, we need to append -bp to it
        # https://www.electrictoolbox.com/show-sendmail-mail-queue/
        if "sendmail" in sendmail_command:
            command = [sendmail_command, '-bp']
        else:
            command = [sendmail_command]

        # Listing the directory might require sudo privileges
        if use_sudo:
            try:
                os.system('setsid sudo -l < /dev/null')
                command.insert(0, 'sudo')
            except OSError as e:
                self.log.exception("trying to retrieve %s with sudo failed with return code %s", command, e)

        self.log.debug(command)

        mail_queue, err, retcode = get_subprocess_output(command, self.log, False)
        self.log.debug("Error: %s", err)
        queue_count = self._parse_mail_queue_size(mail_queue)
        self.log.info("Number of mails in the queue: %s", queue_count)

        return queue_count

    @staticmethod
    def _parse_mail_queue_size(mail_queue):
        lines = [line.strip() for line in mail_queue.splitlines() if line.strip()]
        if not lines:
            return 0

        total_requests = []
        for line in lines:
            if 'total requests' in line.lower():
                try:
                    total_requests.append(int(line.rsplit(':', 1)[-1].strip()))
                except ValueError:
                    continue

        if total_requests:
            return sum(total_requests)

        mail_queue_lower = mail_queue.lower()
        if 'mail queue is empty' in mail_queue_lower:
            return 0

        if any(' is empty' in line.lower() for line in lines):
            return 0

        parts = lines[-1].split()
        if parts:
            try:
                return int(parts[-1])
            except ValueError:
                pass

        raise ValueError('Unable to parse sendmail queue size from command output')
