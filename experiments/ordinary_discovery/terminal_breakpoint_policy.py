"""Target-local immediate software breakpoint policy; no execution/flush trick."""
import re
from experiments.ordinary_discovery.sw_terminal_receipt import require

SETTING='target.process.use-delayed-breakpoints'

def immediate_updates(lldb,debugger,configure=False):
    interpreter=debugger.GetCommandInterpreter();commands=[]
    for command in (['settings set '+SETTING+' false'] if configure else [])+['settings show '+SETTING]:
        result=lldb.SBCommandReturnObject();interpreter.HandleCommand(command,result)
        require(result.Succeeded(),'immediate breakpoint setting command failed')
        output=result.GetOutput() or ''
        commands.append({'command':command,'output':output})
    require(re.fullmatch(re.escape(SETTING)+r' \(boolean\) = false\s*',commands[-1]['output']) is not None,'delayed breakpoints still enabled/unknown')
    return commands
