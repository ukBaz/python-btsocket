import unittest
from unittest import mock

from btsocket import btmgmt_callback
from btsocket import btmgmt_protocol
from btsocket import btmgmt_sync


UNKNOWN_EVENT = b'\x2f\x00\x04\x00\x01\x02\x03\x04'
KNOWN_RESPONSE = b'\x01\x00\xff\xff\x06\x00\x01\x00\x00\x01\x0e\x00'


class TestUnknownEventHandling(unittest.TestCase):

    def test_sync_send_skips_unknown_event(self):
        sock = mock.Mock()
        sock.recv.side_effect = [UNKNOWN_EVENT, KNOWN_RESPONSE]
        command_packet = btmgmt_protocol.command(
            'ReadManagementVersionInformation', None)

        with mock.patch.object(
                btmgmt_sync.btmgmt_protocol, 'command',
                return_value=command_packet) as command, \
                mock.patch.object(
                    btmgmt_sync.btmgmt_socket, 'open',
                    return_value=sock), \
                mock.patch.object(
                    btmgmt_sync.btmgmt_socket, 'close') as close:
            response = btmgmt_sync.send('ignored')

        command.assert_called_once_with('ignored')
        self.assertEqual(2, sock.recv.call_count)
        close.assert_called_once_with(sock)
        self.assertEqual(
            btmgmt_protocol.Commands.ReadManagementVersionInformation,
            response.event_frame.command_opcode)

    def test_callback_reader_skips_unknown_event(self):
        mgmt = btmgmt_callback.Mgmt.__new__(btmgmt_callback.Mgmt)
        mgmt.sock = mock.Mock()
        mgmt.sock.recv.return_value = UNKNOWN_EVENT
        mgmt._event_callbacks = {}
        mgmt.running = True
        mgmt.stop = mock.Mock()

        mgmt.reader()

        mgmt.sock.recv.assert_called_once_with(100)
        mgmt.stop.assert_not_called()

    def test_known_event_without_layout_returns_none(self):
        # IndexAddedEvent (0x0004), controller 0, no parameters
        packet = b'\x04\x00\x00\x00\x00\x00'

        self.assertIsNone(btmgmt_protocol.reader(packet))


if __name__ == '__main__':
    unittest.main()
