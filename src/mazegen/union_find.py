"""
Union-Find (Disjoint Set Union) data structure.

Used by Kruskal's algorithm to efficiently track connected
components and detect cycles.

Implements two key optimizations:
1. Path compression: Flattens tree during find operations
2. Union by rank: Attaches smaller tree under larger tree

Time Complexity: O(α(n)) per operation where α is inverse Ackermann
Space Complexity: O(n)
"""

from typing import List


class UnionFind:
    """
    Union-Find data structure for tracking disjoint sets.

    Each element starts in its own set. The union operation merges
    sets, and the find operation returns the representative (root)
    of an element's set.

    Example:
        >>> uf = UnionFind(10)
        >>> uf.union(0, 1)
        True
        >>> uf.union(1, 2)
        True
        >>> uf.connected(0, 2)
        True
        >>> uf.connected(0, 5)
        False
    """

    def __init__(self, size: int) -> None:
        """
        Initialize Union-Find with `size` elements.

        Args:
            size: Number of elements (0 to size-1).
        """
        # Each element is its own parent initially
        self.parent: List[int] = list(range(size))
        # Rank is used for union by rank optimization
        self.rank: List[int] = [0] * size

    def find(self, x: int) -> int:
        """
        Find the root/representative of element x.

        Uses path compression: all nodes on the path to root
        are directly connected to root after this operation.

        Args:
            x: Element to find root of.

        Returns:
            Root element of the set containing x.
        """
        if self.parent[x] != x:
            # Path compression: make parent point directly to root
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x: int, y: int) -> bool:
        """
        Unite the sets containing x and y.

        Uses union by rank: smaller tree attached under larger tree.
        This keeps the tree balanced.

        Args:
            x: First element.
            y: Second element.

        Returns:
            True if sets were different (union performed),
            False if already in same set.
        """
        root_x = self.find(x)
        root_y = self.find(y)

        if root_x == root_y:
            return False  # Already in same set

        # Union by rank: attach smaller tree under larger tree
        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y
        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x
        else:
            self.parent[root_y] = root_x
            self.rank[root_x] += 1

        return True

    def connected(self, x: int, y: int) -> bool:
        """
        Check if x and y are in the same set.

        Args:
            x: First element.
            y: Second element.

        Returns:
            True if in same set, False otherwise.
        """
        return self.find(x) == self.find(y)
