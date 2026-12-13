// PyObject
struct _object {
  union {
    Py_ssize_t ob_refcnt;              // reference count (the object is freed when it hits 0)
    uint32_t   ob_refcnt_split[2];     // 3.12+: also used to mark "immortal" objects (none, small ints...)
  };
  struct _typeobject *ob_type;         // the object's type (an "instance-of" link): type(x) in python
}

// PyVarObject
struct _varobject {
  PyObject   ob_base;                  // refcnt + type
  Py_ssize_t ob_size;                  // number of items in the variable-length part
}

// PyTypeObject
struct _typeobject {
  PyObject_VAR_HEAD                    // ob_refcnt, ob_type (-> &PyType_Type), ob_size

  // identity & memory layout
  const char *tp_name;                 // "int", "str", "module.Class"
  Py_ssize_t  tp_basicsize;            // size of the fixed part of an instance
  Py_ssize_t  tp_itemsize;             // size per item for variable-size instances (0 if fixed)

  // lifecycle
  destructor  tp_dealloc;              // frees an instance when refcnt reaches 0
  Py_ssize_t  tp_vectorcall_offset;    // where the fast-call pointer sits inside an instance
  getattrfunc tp_getattr;              // legacy (char*) attribute get
  setattrfunc tp_setattr;              // legacy (char*) attribute set
  PyAsyncMethods *tp_as_async;         // __await__, __aiter__, __anext__
  reprfunc    tp_repr;                 // repr(x)

  // protocol tables (operator overloading)
  PyNumberMethods   *tp_as_number;     // + - * / bool() int() ...
  PySequenceMethods *tp_as_sequence;   // len(), x[i], in
  PyMappingMethods  *tp_as_mapping;    // x[key]

  hashfunc     tp_hash;                // hash(x)
  ternaryfunc  tp_call;                // x(...)
  reprfunc     tp_str;                 // str(x)
  getattrofunc tp_getattro;            // x.attr (object-name version)
  setattrofunc tp_setattro;            // x.attr = v
  PyBufferProcs *tp_as_buffer;         // buffer protocol (memoryview)

  unsigned long tp_flags;              // Py_TPFLAGS_*: HEAPTYPE, BASETYPE, LONG_SUBCLASS, HAVE_GC ...
  const char   *tp_doc;                // __doc__

  // garbage collector support
  traverseproc tp_traverse;            // visits references held by an instance (cycle detection)
  inquiry      tp_clear;               // breaks reference cycles

  richcmpfunc  tp_richcompare;         // == != < <= > >=
  Py_ssize_t   tp_weaklistoffset;      // offset of the weakref list inside an instance

  getiterfunc  tp_iter;                // iter(x)
  iternextfunc tp_iternext;            // next(x)

  // class body: methods, members, properties
  PyMethodDef *tp_methods;             // C methods, e.g. str.upper
  PyMemberDef *tp_members;             // C struct fields exposed as attributes
  PyGetSetDef *tp_getset;              // computed attributes, e.g. int.real

  // inheritance ("subclass-of")
  struct _typeobject *tp_base;         // main parent class; NULL only for `object`
  PyObject    *tp_dict;                // the class __dict__
  descrgetfunc tp_descr_get;           // __get__ (descriptor protocol)
  descrsetfunc tp_descr_set;           // __set__ / __delete__
  Py_ssize_t   tp_dictoffset;          // offset of an instance's __dict__ (0 = none)

  // instance creation: what runs when you call a type, e.g. int("5")
  initproc  tp_init;                   // __init__
  allocfunc tp_alloc;                  // allocates raw memory
  newfunc   tp_new;                    // __new__ (builds the instance)
  freefunc  tp_free;                   // releases memory
  inquiry   tp_is_gc;                  // is this instance tracked by the GC?

  PyObject *tp_bases;                  // __bases__ tuple; () for object
  PyObject *tp_mro;                    // __mro__ tuple, e.g. (int, object)
  PyObject *tp_cache;                  // unused
  void     *tp_subclasses;             // used by __subclasses__()
  PyObject *tp_weaklist;               // weak references to the type itself
  destructor tp_del;                   // legacy __del__
  unsigned int tp_version_tag;         // method-cache invalidation stamp
  destructor tp_finalize;              // PEP 442 __del__
  vectorcallfunc tp_vectorcall;        // fast path for calling the type itself
  unsigned char tp_watched;            // 3.12+: type watchers bitmask
}



// type, the creator of all types (it points to itself)
// object, the root of inheritance (no parent, but created by type)
// int, str, list, function, generator, etc.. created by type, has base class object
//
// Example:
// object    ob_type = type    tp_base = NULL    tp_mro = (<class 'object'>,)
// int       ob_type = type    tp_base = object  tp_mro = (<class 'int'>, <class 'object'>)
// str       ob_type = type    tp_base = object  tp_mro = (<class 'str'>, <class 'object'>)
// type      ob_type = type    tp_base = object  tp_mro = (<class 'type'>, <class 'object'>)
