"""
Assignment: Data Structures & Systems Design (SE Intern)
"""

# ============================================================
# Problem 1: LRU Cache Implementation
# ============================================================
# Explanation:
# I use a hash map (dict) for O(1) key lookups and a doubly linked list
# for O(1) insertions/removals while tracking usage order. The hash map
# stores key->node mappings. The doubly linked list places the most
# recently used (MRU) item at the head and the least recently used (LRU)
# item at the tail.
#
# On get(): the node is moved to head (MRU position) in O(1) via the
# hash map lookup + list pointer rewiring.
#
# On put(): if the key exists, its value is updated in-place and the node
# moves to head. If the cache is full, the tail's previous node (LRU) is
# evicted from both the list and the hash map.
#
# The hash map alone cannot track order; a linked list alone cannot
# provide O(1) lookup. Together they achieve O(1) for both operations.


class Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}                     # key -> Node

        # Dummy head/tail to eliminate edge cases
        self.head = Node()                  # MRU sentinel
        self.tail = Node()                  # LRU sentinel
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node: Node) -> None:
        """Splice a node out of the doubly linked list in O(1)."""
        node.prev.next = node.next
        node.next.prev = node.prev

    def _insert_after_head(self, node: Node) -> None:
        """Insert a node immediately after the dummy head (MRU position)."""
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1

        node = self.cache[key]
        self._remove(node)
        self._insert_after_head(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            # Update in-place — avoids allocating a new node
            node = self.cache[key]
            node.value = value
            self._remove(node)
            self._insert_after_head(node)
            return

        node = Node(key, value)
        self.cache[key] = node
        self._insert_after_head(node)

        if len(self.cache) > self.capacity:
            lru = self.tail.prev
            self._remove(lru)
            del self.cache[lru.key]


# ============================================================
# Problem 2: Event Scheduler
# ============================================================
# Explanation:
#
# can_attend_all:
#   I sort events by start time, then compare each event's start with
#   the previous event's end. If start < previous_end, they overlap and
#   the person cannot attend all. Adjacent events (end == start) are
#   allowed, so I use '<' not '<='.
#
# min_rooms_required:
#   I use the "meeting rooms II" algorithm: separate start and end times
#   into two sorted arrays, then walk through with two pointers. Whenever
#   a start occurs before the next end, a new room is needed (increment
#   room count). Whenever an end occurs at or before a start, a room is
#   freed (decrement). The peak room count is the answer.
#
#   This works because each start/end represents a discrete event in time.
#   By processing them in chronological order, we track the maximum number
#   of simultaneous meetings. Sorting the arrays lets us scan in O(n) after
#   the O(n log n) sort.
#
#   Alternative approach (min-heap):
#     Sort events by start time, then iterate. Use a min-heap to track end
#     times of ongoing meetings. For each event, pop all ended meetings
#     (heap top <= current start), then push the current end. The heap size
#     at its peak is the answer. Same O(n log n) but less pointer manipulation.


def can_attend_all(events: list[tuple[int, int]]) -> bool:
    """Return True if no two events overlap (adjacent events are allowed)."""
    if not events:
        return True

    sorted_events = sorted(events, key=lambda e: e[0])

    for i in range(1, len(sorted_events)):
        if sorted_events[i][0] < sorted_events[i - 1][1]:
            return False

    return True


def min_rooms_required(events: list[tuple[int, int]]) -> int:
    """Return the minimum number of rooms needed to host all events.

    Uses the two-pointer (chronological) approach — O(n log n) time, O(n) space.
    """
    if not events:
        return 0

    starts = sorted(e[0] for e in events)
    ends   = sorted(e[1] for e in events)

    rooms = 0
    max_rooms = 0
    s = e = 0

    while s < len(events):
        if starts[s] < ends[e]:
            rooms += 1
            max_rooms = max(max_rooms, rooms)
            s += 1
        else:
            rooms -= 1
            e += 1

    return max_rooms


# Alternative min-heap implementation (same complexity, different trade-offs):
#
# from heapq import heappush, heappop
#
# def min_rooms_required_heap(events):
#     if not events:
#         return 0
#     events.sort(key=lambda e: e[0])
#     heap = []  # stores end times of ongoing meetings
#     max_rooms = 0
#     for start, end in events:
#         while heap and heap[0] <= start:
#             heappop(heap)
#         heappush(heap, end)
#         max_rooms = max(max_rooms, len(heap))
#     return max_rooms


# ============================================================
# Final Discussion & Analysis
# ============================================================

"""
---------------------------------------------------------------------
1. TIME & SPACE COMPLEXITY
---------------------------------------------------------------------

LRU Cache
  get() -> O(1) time, O(1) additional space
  put() -> O(1) time, O(capacity) space
  Overall space: O(capacity) — hash map stores at most 'capacity' nodes,
  and the doubly linked list holds exactly 'capacity' nodes.

Event Scheduler
  can_attend_all()
    Time: O(n log n) — dominated by sorting
    Space: O(n) — I use sorted() which creates a new list (avoids
           mutating the caller's input)
  min_rooms_required()  (two-pointer)
    Time: O(n log n) — sorting starts and ends separately
    Space: O(n) — two sorted lists of length n

  min_rooms_required()  (min-heap alternative)
    Time: O(n log n) — sorting events, then n heap push/pop O(log n)
    Space: O(n) — heap can hold all events in worst case

---------------------------------------------------------------------
2. TRADE-OFFS: HASH MAP + DOUBLY LINKED LIST
---------------------------------------------------------------------

A doubly linked list alone cannot find a key in O(1); you'd have to
scan O(n). A hash map alone cannot track relative order of keys; to
find the LRU item you'd need to scan all entries or maintain a separate
timestamp (O(n) eviction).

The combination solves both:
  - Hash map gives O(1) access to any node by key.
  - Doubly linked list gives O(1) removal from any position and O(1)
    insertion at the head — essential for promoting a node to MRU and
    evicting the LRU node from the tail.

Alternatives considered:
  - OrderedDict (Python): built on a dict + doubly linked list internally,
    so it's the same approach with a standard library wrapper.
  - Array + timestamp: O(n) eviction, doesn't meet the O(1) requirement.

---------------------------------------------------------------------
3. FUTURE PROOFING: ROOM ASSIGNMENT
---------------------------------------------------------------------

To assign specific room labels (e.g., "Room A", "Room B") to each event,
I would modify the algorithm to:

  1. Maintain a pool of available rooms (e.g., a min-heap or a queue of
     room names).
  2. When an event starts, pop a room from the pool and assign it.
  3. When an event ends, push its room back into the pool.
  4. Use a min-heap of (end_time, room) to know when rooms free up.

  This gives a mapping: {event_index -> room_name} and still runs in
  O(n log n).

---------------------------------------------------------------------
4. CONCURRENCY: THREAD-SAFE LRU CACHE
---------------------------------------------------------------------

To make the LRU Cache thread-safe:

  1. Add a threading.Lock (or threading.RLock for reentrancy) to the
     cache.
  2. Wrap get(), put(), and any internal helpers with with self.lock:.
  3. Hold the lock for the entire operation to prevent interleaved
     state changes (e.g., two threads evicting the same node).

  For read-heavy workloads, a ReadWriteLock could improve performance
  by allowing concurrent reads while serializing writes.
"""


# ============================================================
# Verification — test cases that demonstrate correctness
# ============================================================

if __name__ == "__main__":

    # --- LRU Cache tests ---
    cache = LRUCache(2)
    cache.put(1, 10)
    cache.put(2, 20)
    assert cache.get(1) == 10       # 1 is MRU, 2 is LRU
    cache.put(3, 30)                # evicts key 2 (LRU)
    assert cache.get(2) == -1       # evicted
    assert cache.get(3) == 30       # 3 is MRU, 1 is LRU
    cache.put(4, 40)                # evicts key 1
    assert cache.get(1) == -1
    assert cache.get(3) == 30
    assert cache.get(4) == 40

    # Update existing key — should NOT change eviction order incorrectly
    cache2 = LRUCache(2)
    cache2.put(1, 1)
    cache2.put(2, 2)
    cache2.put(1, 100)              # update, makes 1 MRU
    cache2.put(3, 3)                # evicts 2 (LRU), not 1
    assert cache2.get(1) == 100
    assert cache2.get(2) == -1
    assert cache2.get(3) == 3

    # --- Event Scheduler tests ---
    # can_attend_all
    assert can_attend_all([(9, 10), (10, 11), (11, 12)]) is True   # adjacent OK
    assert can_attend_all([(9, 11), (10, 12)]) is False             # overlap
    assert can_attend_all([]) is True                               # empty
    assert can_attend_all([(1, 5)]) is True                         # single event

    # min_rooms_required
    assert min_rooms_required([(9, 10), (10, 11), (11, 12)]) == 1  # sequential → 1 room
    assert min_rooms_required([(9, 11), (10, 12), (11, 13)]) == 2  # max 2 overlapping
    assert min_rooms_required([(9, 12), (10, 11), (11, 13)]) == 2  # max 2
    assert min_rooms_required([]) == 0
    assert min_rooms_required([(1, 2)]) == 1

    print("All tests passed.")
