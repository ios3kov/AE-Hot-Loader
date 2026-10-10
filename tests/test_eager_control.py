import unittest
from experiments.ordinary_discovery.eager_control import configure, setting_value, SETTING


class Reply:
    def __init__(self): self.ok=True; self.output=''; self.error=''
    def Succeeded(self): return self.ok
    def GetOutput(self): return self.output
    def GetError(self): return self.error


class LLDB:
    SBCommandReturnObject=Reply


class Interpreter:
    def __init__(self, replies): self.replies=iter(replies); self.commands=[]
    def HandleCommand(self, text, reply):
        self.commands.append(text)
        reply.ok, reply.output=next(self.replies)


class EagerConfiguration(unittest.TestCase):
    def test_unavailable_does_not_attempt_set(self):
        i=Interpreter([(False,'')])
        self.assertEqual(configure(i,LLDB)['status'],'EAGER_MODE_UNAVAILABLE_OR_REFUSED')
        self.assertEqual(i.commands,['settings show '+SETTING])

    def test_unrecognized_output_refuses(self):
        for text in ('other (boolean) = false', SETTING+' (boolean) = maybe', SETTING+' (boolean) = true\nextra'):
            i=Interpreter([(True,text)])
            self.assertEqual(configure(i,LLDB)['status'],'EAGER_MODE_UNAVAILABLE_OR_REFUSED')
            self.assertEqual(len(i.commands),1)

    def test_accepted_but_not_honored_refuses(self):
        i=Interpreter([(True,SETTING+' (boolean) = true'),(True,''),(True,SETTING+' (boolean) = true')])
        self.assertEqual(configure(i,LLDB)['status'],'EAGER_READBACK_REFUSED')

    def test_success_requires_false_readback(self):
        i=Interpreter([(True,SETTING+' (boolean) = true'),(True,''),(True,SETTING+' (boolean) = false\n')])
        result=configure(i,LLDB)
        self.assertEqual(result['status'],'EAGER_CONFIGURED')
        self.assertTrue(result['before_target_execution'])
        self.assertEqual(len(result['commands']),3)

    def test_failed_set_stops_before_readback(self):
        i=Interpreter([(True,SETTING+' (boolean) = true'),(False,'')])
        self.assertEqual(configure(i,LLDB)['status'],'EAGER_MODE_UNAVAILABLE_OR_REFUSED')
        self.assertEqual(len(i.commands),2)


if __name__=='__main__': unittest.main()
