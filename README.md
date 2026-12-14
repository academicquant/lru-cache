# LRU cache in Python: O(1) get and put with a hash map and a doubly linked list

The LRU cache is a question I'd expect you to meet in a software engineering or quant developer interview. I think it's asked so often because it checks whether you can put two data structures together. You're asked for a cache that holds at most a fixed number of keys. When it's full and a new key comes in, it has to throw away the key that was used longest ago. Both `get` and `put` must run in constant time.

A dictionary on its own gives you the constant-time lookup but it can't tell you which key is the oldest. A list kept in order of use can tell you that, although moving a key to the end would then cost you a scan. So you keep both. The dictionary maps each key to a node. The nodes sit in a doubly linked list that runs from the key used longest ago to the key used last. When you touch a key you unlink its node and put it at the end, which is only four pointer changes. When the cache is full you drop the node at the front.

I've put a dummy node at each end of the list in `lru.py`, so you never have to check whether the list is empty when you link or unlink. Also, `key in cache` doesn't count as a use. I may be wrong, but I think that's what most people would expect from it. `get` takes a default as well, so you can tell a stored `None` from a miss.

```python
from lru import LRUCache, cached

c = LRUCache(2)
c.put(1, "a"); c.put(2, "b")
c.get(1)          # "a", and 1 is now the newest
c.put(3, "c")     # 2 was used longest ago, so it goes
c.get(2)          # None

@cached(64)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)
```

## Tests

You can run them with `python3 -m unittest test_lru` and you'll only need the standard library. However, the one I'd read first is the main test, which runs 20,000 random gets and puts at each of five capacities and checks every answer (and the order of the keys as well) against a slow version that keeps a plain list. The others cover a capacity of 1 and updating a key that's already there. There's also one that puts ten keys into a cache of 3 and reads them all back, which should give you 3 hits and 7 misses, and a cached Fibonacci that calls the function once for each of the 61 arguments up to `fib(60)`.

When I timed 200,000 mixed operations at a capacity of 1,000 on my laptop, this version took 0.06 seconds whereas the list version took 3.0 seconds. So it's about 50 times faster, though you'd probably get different numbers on your own machine.

## More practice

If you'd like more problems like this one, I've written coding interview problems with worked solutions in six languages at https://academicquant.co.uk/coding-interview-course?utm_source=github&utm_medium=post&utm_campaign=github-lru-cache

MIT licence.
