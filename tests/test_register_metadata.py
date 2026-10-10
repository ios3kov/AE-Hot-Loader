import unittest

from experiments.ordinary_discovery.register_metadata import classify, parse_response


class MetadataTests(unittest.TestCase):
    def test_actual_shape_and_terminator(self):
        fields = parse_response('packet: qRegisterInfo0\nresponse: name:x0;bitsize:64;offset:0;encoding:uint;format:hex;set:GPR;\n')
        self.assertEqual(fields['name'], 'x0')
        self.assertIsNone(parse_response('response: E45\n'))

    def test_refuse_other_error_empty_duplicate_truncated_and_bounds(self):
        for value in ('response: E01\n', '', 'response: E45\nresponse: E45\n',
                      'response: name:x0;', 'response: name:x0;name:x1;',
                      'response: name:x0;bitsize:0;offset:0;encoding:uint;format:hex;',
                      'response: name:x0;bitsize:64;offset:-1;encoding:uint;format:hex;',
                      'response: ' + 'x'*8192):
            with self.subTest(value=value[:60]), self.assertRaises(ValueError):
                parse_response(value)

    def test_advertised_names_are_not_physical_state(self):
        entries=[dict(index=1, fields=dict(name='bvr0'))]
        self.assertEqual(classify(entries, True)['status'], 'DEBUG_NAMES_ADVERTISED')
        self.assertEqual(classify(entries, True)['physical_state'], 'NOT_READ')
        self.assertEqual(classify(entries, False)['status'], 'SURVEY_INCOMPLETE')
        self.assertEqual(classify([dict(fields=dict(name='x0'))], True)['status'], 'NO_DEBUG_NAMES_ADVERTISED')


if __name__ == '__main__':
    unittest.main()
