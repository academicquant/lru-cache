import random
import unittest

from lru import LRUCache, cached


class SlowLRU:
    """This does the same job the obvious way with a plain list that I keep in order of use, so every get and put has
    to scan it. It's probably far too slow to use but it's hard to get wrong, which is why I check the fast one against it."""

    def __init__(self, capacity):
        self.capacity, self.items = capacity, []

    def get(self, key, default=None):
        for i, (k, v) in enumerate(self.items):
            if k == key:
                self.items.append(self.items.pop(i))
                return v
        return default

    def put(self, key, value):
        for i, (k, _) in enumerate(self.items):
            if k == key:
                self.items.pop(i)
                break
        else:
            if len(self.items) == self.capacity:
                self.items.pop(0)
        self.items.append((key, value))

    def keys(self):
        return [k for k, _ in self.items]


class T(unittest.TestCase):
    def test_the_textbook_sequence(self):
        c = LRUCache(2)
        c.put(1, "a"); c.put(2, "b")
        self.assertEqual(c.get(1), "a")
        c.put(3, "c")                      # you used 2 longest ago so that's the one that goes
        self.assertIsNone(c.get(2))
        c.put(4, "d")                      # and now it's 1 that goes
        self.assertIsNone(c.get(1))
        self.assertEqual((c.get(3), c.get(4)), ("c", "d"))
        self.assertEqual(c.keys(), [3, 4])

    def test_put_on_an_old_key_updates_it_and_counts_as_a_use(self):
        c = LRUCache(2)
        c.put("x", 1); c.put("y", 2); c.put("x", 10)
        c.put("z", 3)
        self.assertEqual((c.get("x"), c.get("y"), c.get("z")), (10, None, 3))
        self.assertEqual(len(c), 2)

    def test_in_does_not_count_as_a_use(self):
        c = LRUCache(2)
        c.put("x", 1); c.put("y", 2)
        self.assertIn("x", c)
        c.put("z", 3)
        self.assertNotIn("x", c)

    def test_capacity_one_and_bad_capacity(self):
        c = LRUCache(1)
        c.put("a", 1); c.put("b", 2)
        self.assertEqual((c.get("a"), c.get("b"), len(c)), (None, 2, 1))
        with self.assertRaises(ValueError):
            LRUCache(0)

    def test_a_stored_none_is_told_apart_from_a_miss(self):
        c = LRUCache(2)
        c.put("k", None)
        self.assertIsNone(c.get("k", "missing"))
        self.assertEqual(c.get("other", "missing"), "missing")

    def test_agrees_with_the_slow_version_on_random_operations(self):
        rng = random.Random(20261214)
        for capacity in (1, 2, 3, 7, 16):
            fast, slow = LRUCache(capacity), SlowLRU(capacity)
            for step in range(20_000):
                key = rng.randrange(capacity * 3)
                if rng.random() < 0.5:
                    fast.put(key, step); slow.put(key, step)
                else:
                    self.assertEqual(fast.get(key), slow.get(key))
                if step % 97 == 0:
                    self.assertEqual(fast.keys(), slow.keys())
            self.assertEqual(fast.keys(), slow.keys())
            self.assertLessEqual(len(fast), capacity)

    def test_counters_add_up(self):
        c = LRUCache(3)
        for k in range(10):
            c.put(k, k)
        got = [c.get(k) for k in range(10)]
        self.assertEqual(got, [None] * 7 + [7, 8, 9])
        self.assertEqual((c.hits, c.misses, c.evictions), (3, 7, 7))

    def test_cached_fibonacci_calls_the_function_once_per_argument(self):
        calls = []

        @cached(64)
        def fib(n):
            calls.append(n)
            return n if n < 2 else fib(n - 1) + fib(n - 2)

        self.assertEqual(fib(60), 1548008755920)
        self.assertEqual(sorted(calls), list(range(61)))
        self.assertEqual(fib(60), 1548008755920)
        self.assertEqual(len(calls), 61)


if __name__ == "__main__":
    unittest.main()
