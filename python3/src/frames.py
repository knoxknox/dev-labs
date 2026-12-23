import dis

##
# Regular functions destroys their stack frame on return.
# Yield pauses the function and saves its stack frame on the heap.
#
# PyGenObject / PyCoroObject => PyFrameObject (gi_frame)
# gi_frame => f_back, f_code, f_lineno, f_locals, f_globals, f_builtins
#
# R = Regular function (return)
# G = Generator function (yield)
# +----------------------------------------------------------------------------------------------------+
# | Frame allocation    | R: Created on the call stack when called                                     |
# |                     | G: Created on the heap inside a generator object when next() is first called |
# |----------------------------------------------------------------------------------------------------|
# | On call             | R: Pushes a frame onto the call stack and runs immediately                   |
# |                     | G: Does not run code, returns a generator object holding a suspended frame   |
# |----------------------------------------------------------------------------------------------------|
# | On next             | R: N/A                                                                       |
# |                     | G: Pushes the saved frame onto the call stack and runs until yield           |
# |----------------------------------------------------------------------------------------------------|
# | On exit             | R: Frame is popped and destroyed                                             |
# |                     | G: Frame is detached from the call stack, but keeps it alive in heap memory  |
# |----------------------------------------------------------------------------------------------------|
# | Local variables     | R: Clean after execution                                                     |
# |                     | G: Preserved intact inside gen.gi_frame.f_locals                             |
# |----------------------------------------------------------------------------------------------------|
# | Instruction pointer | R: Lost, next call starts at line 1                                          |
# |                     | G: Saved (gen.gi_frame.f_lasti), next next() resumes at the line after yield |
# +----------------------------------------------------------------------------------------------------+
#

def increment():
    x = 1
    yield x # pause point 1

    x += 1
    yield x # pause point 2

def print_bytecode(gen):
    lasti = gen.gi_frame.f_lasti
    for i in dis.get_instructions(gen.gi_code):
        pointer = ">" if i.offset == lasti else " "
        print(f"{pointer} {i.offset:<4} {i.opname:<20} {i.argrepr}")

gen = increment()

next(gen)
print_bytecode(gen)
print(f"Line: {gen.gi_frame.f_lasti}") # 16
print(f"Locals: {gen.gi_frame.f_locals}\n") # {'x': 1}

next(gen)
print_bytecode(gen)
print(f"Line: {gen.gi_frame.f_lasti}") # 44
print(f"Locals: {gen.gi_frame.f_locals}\n") # {'x': 2}
