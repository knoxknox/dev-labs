import sys

##
# Memory Management:
#   - pymalloc (standard builds)
#   - mimalloc (free-threaded builds)
#
# +-------------------------------------------------------------+
# | x = 42, name = "hello"                                      |
# +-------------------------------------------------------------+
#                                |
# +-------------------------------------------------------------+
# | Level 0: caches and special cases                           |
# |                                                             |
# | - int cache (-5..256)                                       |
# | - string interning (identical strings)                      |
# | - type-specific freelists (list, dict, tuple, float)        |
# +-------------------------------------------------------------+
#                                |
#                                | not in cache?
# +-------------------------------------------------------------+
# | Level 1: pymalloc (objects <= 512 bytes)                    |
# | usedpools[size_class] => pool => freelist => block          |
# |                                                             |
# | - 64 size classes (8, 16, 24, 32, ..., 512)                 |
# | - arena (256kb) => pool (4kb) => block (8-512b)             |
# | - freelist (linked list) => O(1) allocations/deallocations  |
# +-------------------------------------------------------------+
#                                |
#                                | object > 512b?
# +-------------------------------------------------------------+
# | Level 2: malloc / libc                                      |
# |                                                             |
# | - system allocator                                          |
# | - used for large objects                                    |
# +-------------------------------------------------------------+
#                                |
# +-------------------------------------------------------------+
# | Level 3: operating system                                   |
# |                                                             |
# | - mmap / brk / virtualalloc                                 |
# | - virtual memory => physical memory                         |
# +-------------------------------------------------------------+
#

print(sys.getsizeof(1))         # 28 bytes - int
print(sys.getsizeof(3.14))      # 24 bytes - float
print(sys.getsizeof(""))        # 41 bytes - string (0 chars)
print(sys.getsizeof("hello"))   # 46 bytes - string (5 chars)
print(sys.getsizeof([]))        # 56 bytes - list (empty)
print(sys.getsizeof([1, 2, 3])) # 88 bytes - list (3 elements)
print(sys.getsizeof({}))        # 64 bytes - dict (empty)
print(sys.getsizeof((1, 2, 3))) # 72 bytes - tuple (3 elements)
