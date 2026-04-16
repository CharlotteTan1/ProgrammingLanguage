from compiler import Compiler

source = """
x = 10
y = 20
if x > y:
    print(x)
else:
    print(y)
"""

compiler = Compiler(source)

compiler.compile(target="vm", run=True)     
compiler.compile(target="c", run=True)  
compiler.compile(target="python", run=True)  