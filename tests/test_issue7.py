import unittest
from unittest import mock

from btsocket import btmgmt_protocol
from btsocket import btmgmt_sync


COMMAND_COMPLETE_WITHOUT_RESPONSE = (
    b'\x01\x00\x00\x00\x03\x00\x12\x00\x00')


class TestCommandCompleteWithoutResponse(unittest.TestCase):

    def test_send_returns_for_command_without_response_parameters(self):
        sock = mock.Mock()
        sock.recv.side_effect = [
            COMMAND_COMPLETE_WITHOUT_RESPONSE,
            AssertionError('unexpected second receive'),
        ]

        with mock.patch.object(
                btmgmt_sync.btmgmt_socket, 'open',
                return_value=sock), \
                mock.patch.object(
                    btmgmt_sync.btmgmt_socket, 'close') as close:
            response = btmgmt_sync.send('LoadLinkKeys', 0)

        self.assertEqual(1, sock.recv.call_count)
        close.assert_called_once_with(sock)
        self.assertEqual(
            btmgmt_protocol.Commands.LoadLinkKeys,
            response.event_frame.command_opcode)
        self.assertIsNone(response.cmd_response_frame)


if __name__ == '__main__':
    unittest.main()
