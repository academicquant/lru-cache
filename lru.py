class Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:
    """I keep at most `capacity` keys in here and when it's full the key you used longest ago is the one that goes.
    Both get and put should take constant time (however many keys there are)."""

    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self.nodes = {}
        # I've put a dummy node at each end so that you never have to check for an empty list when you link or unlink one.
        self.oldest, self.newest = Node(), Node()
        self.oldest.next, self.newest.prev = self.newest, self.oldest
        self.hits = self.misses = self.evictions = 0

    def __len__(self):
        return len(self.nodes)

    def __contains__(self, key):
        # If you only ask whether a key is in here then I don't count that as using it (I think that's what you'd expect).
        return key in self.nodes

    def _unlink(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _make_newest(self, node):
        last = self.newest.prev
        last.next, node.prev = node, last
        node.next, self.newest.prev = self.newest, node

    def get(self, key, default=None):
        node = self.nodes.get(key)
        if node is None:
            self.misses += 1
            return default
        self.hits += 1
        self._unlink(node)
        self._make_newest(node)
        return node.value

    def put(self, key, value):
        node = self.nodes.get(key)
        if node is not None:
            node.value = value
            self._unlink(node)
            self._make_newest(node)
            return
        if len(self.nodes) == self.capacity:
            gone = self.oldest.next
            self._unlink(gone)
            del self.nodes[gone.key]
            self.evictions += 1
        node = Node(key, value)
        self.nodes[key] = node
        self._make_newest(node)

    def keys(self):
        """The keys in order, which starts with the one you used longest ago and ends with the one you used last."""
        out, node = [], self.oldest.next
        while node is not self.newest:
            out.append(node.key)
            node = node.next
        return out


def cached(capacity):
    """Wraps a function whose arguments can be hashed so that you don't work the same answer out twice. You'll find
    the cache on the wrapper (as `.cache`) if you want to look at its counts."""
    def wrap(fn):
        cache = LRUCache(capacity)
        missing = object()

        def inner(*args):
            value = cache.get(args, missing)
            if value is missing:
                value = fn(*args)
                cache.put(args, value)
            return value

        inner.cache = cache
        return inner
    return wrap
