import sys,unittest,threading,trace,pathlib
root=pathlib.Path(__file__).parent
files=[root/n for n in ('engine.py','app.py','telemetry.py','services.py','diagnosis.py','multi_eval.py','api_contract.py','detectors.py','drift_eval.py','tracing_sdk.py','validation_suite.py')]
seen={str(f):set() for f in files}
def record(frame,event,arg):
    name=frame.f_code.co_filename
    if name in seen:
        if event=='line':
            seen[name].add(frame.f_lineno)
        return record
if __name__=='__main__':
    sys.settrace(record)
    threading.settrace(record)
    with open(root/'docs/tests.txt','w') as stream:
        outcome=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.discover(str(root)))
        sys.settrace(None)
        threading.settrace(None)
        for f in files:
            lines=set(trace._find_executable_linenos(str(f)))-{0}
            covered=lines&seen[str(f)]
            print(f.name,len(covered),'/',len(lines),'executable lines; missed',sorted(lines-covered),file=stream)
    print((root/'docs/tests.txt').read_text())
    sys.exit(not outcome.wasSuccessful())
    
