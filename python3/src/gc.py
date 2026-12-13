import gc

##
# Garbage Collection:
#   - reference counting
#   - cyclic garbage collector (generational mark-and-sweep)
#
# Reference counting
# 1) Object created, its count = 1.
# 2) The count goes up when you add a reference (count += 1).
# 3) The count goes down when a reference goes away (ex: del, reassigning the name, etc.., count -= 1).
# 4) When count = 0, the object is freed (__del__, decrease counter of every object it refers, frees memory).
# Note: without GIL - biased reference counting (object's owner thread uses non-atomic instructions, other threads not).
#
# Cyclic garbage collector
# Only tracks container objects: sets, dicts, lists, class instances, etc..
# Simple values like int, str, bool, range, etc.. can't form cycles, so it ignores them.
#
# Generations
# With GIL: 3 generations (gen0/gen1/gen2); each is a linked list; thresholds per generation = (2000, 10, 10);
# Without GIL: 1 generation; objects live in mimalloc heaps; each cycle (2000) stops all threads and scans the whole heap;
#
# Steps of one collection
# 1) Copy each object's refcount into gc_refs field.
# 2) Traverses all objects and decrements gc_refs for every internal reference found within group.
# 3) Find the objects still referenced from outside (gc_refs > 0). Those are alive, and so is everything they reach.
# 4) Everything else is a garbage. Clear weakrefs to it, run __del__, and break the cycles. Reference counting frees the objects.
#
# Example:
# +--------+-------------+--------------+-----------------------+----------------------------------+-----------+
# | Object | 1. Refcount | 2. Decrement | 3. Used from outside? | 3. Reached from an alive object? | 4. Result |
# +--------+-------------+--------------+-----------------------+----------------------------------+-----------+
# | d      | 1 (var d)   | 1 - 0 = 1    | yes                   | -                                | alive     |
# | c      | 1 (d -> c)  | 1 - 1 = 0    | no                    | yes (d -> c)                     | alive     |
# | a      | 1 (b -> a)  | 1 - 1 = 0    | no                    | no                               | garbage   |
# | b      | 1 (a -> b)  | 1 - 1 = 0    | no                    | no                               | garbage   |
# +--------+-------------+--------------+-----------------------+----------------------------------+-----------+
#

a = []
b = []
c = []
d = [c]

a.append(b)
b.append(a)

del a, b, c

print(gc.collect()) # 2 => a and b are freed
print(d)            # [[]] => d and c (d[0]) are still alive
