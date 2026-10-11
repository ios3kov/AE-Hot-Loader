"""Reject TLS-shaped BLR and ambiguous/mismatched incoming parameter transfers."""
import struct
import unittest
from experiments.ordinary_discovery.prepare_guarded_ancestry import typed_call

class Image:
    def __init__(self, words):
        self.data=struct.pack('<'+'I'*len(words),*words)
    def bytes(self, pc, size):
        return self.data[pc:pc+size]

class TypedCallTests(unittest.TestCase):
    def words(self):
        return [0xf81e83a0,0xb81e43a1,0xf81d83a2, # incoming fn,key,out
                0x91004000,0xf9400008,0xd63f0100, # unrelated indirect TLS-shaped call
                0xf85e83a8,0xb85e43a0,0xf85d83a1,0xd63f0100,0xd65f03c0]
    def test_select_parameter_derived_call(self):
        words=self.words();r=typed_call(Image(words),0,len(words)*4,{'words':[]})
        self.assertEqual(r['call'],36);self.assertEqual(r['FP_slots'],[-24,-28,-40])
    def test_reject_wrong_slot_register_or_call(self):
        for index,replacement in [(6,0xf85d83a8),(7,0xb85e43a1),(9,0xd63f0120)]:
            words=self.words();words[index]=replacement
            with self.assertRaises(ValueError):typed_call(Image(words),0,len(words)*4,{'words':[]})
    def test_reject_two_matching_calls(self):
        words=self.words()+self.words()[6:10]
        with self.assertRaises(ValueError):typed_call(Image(words),0,len(words)*4,{'words':[]})
    def test_reject_unknown_parameter_store(self):
        words=self.words();words[0]=0xf9400000
        with self.assertRaises(ValueError):typed_call(Image(words),0,len(words)*4,{'words':[]})

if __name__=='__main__':unittest.main()
