import unittest
from experiments.ordinary_discovery.standalone_scalar import verify_runtime_images


class RuntimeImages(unittest.TestCase):
    manifest = dict(framework='/x/LLDB.framework/LLDB', python_framework='/x/Python3.framework/Python3',
                    python_launcher='/x/Python3.framework/Resources/Python.app/Contents/MacOS/Python')

    def test_launcher_and_extension_are_not_second_runtime(self):
        m = self.manifest
        images = sorted([m['framework'], m['python_framework'], m['python_launcher'],
                         '/x/Python3.framework/lib/_ctypes.so'])
        self.assertEqual(verify_runtime_images(images, m), ([m['framework']], [m['python_framework']]))

    def test_other_framework_or_second_python_refuses(self):
        m = self.manifest; good = [m['framework'], m['python_framework'], m['python_launcher']]
        for bad in [good + ['/other/libpython3.9.dylib'], good + ['/other/LLDB'],
                    good[1:], good[:-1], [m['framework'], '/other/Python3', m['python_launcher']]]:
            with self.assertRaises(ValueError): verify_runtime_images(bad, m)


if __name__ == '__main__': unittest.main()
