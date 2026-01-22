from collections import deque

class BTreeNode:
    def __init__(self, t, leaf=True):
        self.t = t
        self.keys = []
        self.children = []
        self.leaf = leaf

class BTree:
    def __init__(self, t):
        self.t = t
        self.root = BTreeNode(t)

    def search(self, node, key):
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
#1 , 2 , 20  , 30           =>19
        if i < len(node.keys) and node.keys[i] == key:
            return node

        if node.leaf:
            return None

        return self.search(node.children[i], key)

    def split_child(self, parent, i):
        t = self.t
        y = parent.children[i]
        z = BTreeNode(t, y.leaf)

        parent.keys.insert(i, y.keys[t - 1])
        parent.children.insert(i + 1, z)

        z.keys = y.keys[t:]
        y.keys = y.keys[:t - 1]

        if not y.leaf:
            z.children = y.children[t:]
            y.children = y.children[:t]

    def insert_non_full(self, node, key):
        i = len(node.keys) - 1

        if node.leaf:
            node.keys.append(0)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                i -= 1
            node.keys[i + 1] = key
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1

            if len(node.children[i].keys) == 2 * self.t - 1:
                self.split_child(node, i)
                if key > node.keys[i]:
                    i += 1

            self.insert_non_full(node.children[i], key)

    def insert(self, key):
        root = self.root

        if len(root.keys) == 2 * self.t - 1:
            new_root = BTreeNode(self.t, False)
            new_root.children.append(root)
            self.split_child(new_root, 0)
            self.root = new_root
            self.insert_non_full(new_root, key)
        else:
            self.insert_non_full(root, key)
   
    def delete(self, key):
        if not self.root:
            return

        self._delete(self.root, key)

        # If root becomes empty, reduce height
        if len(self.root.keys) == 0 and not self.root.leaf:
            self.root = self.root.children[0]

    def _delete(self, node, key):
        t = self.t
        i = 0

        while i < len(node.keys) and key > node.keys[i]:
            i += 1

        # CASE 1: key found in this node
        if i < len(node.keys) and node.keys[i] == key:

            # Case 1a: node is leaf
            if node.leaf:
                node.keys.pop(i)
                return

            # Case 1b: internal node
            if len(node.children[i].keys) >= t:
                pred = node.children[i]
                while not pred.leaf:
                    pred = pred.children[-1]
                node.keys[i] = pred.keys[-1]
                self._delete(node.children[i], pred.keys[-1])

            elif len(node.children[i + 1].keys) >= t:
                succ = node.children[i + 1]
                while not succ.leaf:
                    succ = succ.children[0]
                node.keys[i] = succ.keys[0]
                self._delete(node.children[i + 1], succ.keys[0])

            else:
                self._merge(node, i)
                self._delete(node.children[i], key)

        else:       
            if node.leaf:
                return

            if len(node.children[i].keys) < t:
                self._fix(node, i)

            if i > len(node.keys):
                self._delete(node.children[i - 1], key)
            else:
                self._delete(node.children[i], key)

    def _fix(self, node, i):
        t = self.t

        if i > 0 and len(node.children[i - 1].keys) >= t:
            left = node.children[i - 1]
            child = node.children[i]

            child.keys.insert(0, node.keys[i - 1])
            node.keys[i - 1] = left.keys.pop()

            if not left.leaf:
                child.children.insert(0, left.children.pop())

        elif i < len(node.children) - 1 and len(node.children[i + 1].keys) >= t:
            right = node.children[i + 1]
            child = node.children[i]

            child.keys.append(node.keys[i])
            node.keys[i] = right.keys.pop(0)

            if not right.leaf:
                child.children.append(right.children.pop(0))

        else:
            if i < len(node.children) - 1:
                self._merge(node, i)
            else:
                self._merge(node, i - 1)

    def _merge(self, node, i):
        child = node.children[i]
        sibling = node.children[i + 1]

        child.keys.append(node.keys.pop(i))
        child.keys.extend(sibling.keys)

        if not child.leaf:
            child.children.extend(sibling.children)

        node.children.pop(i + 1)



    def print_level_wise(self):
        if self.root is None:
            return

        q = deque([self.root])
        level = 0

        while q:
            size = len(q)
            print(f"Level {level}:", end=" ")

            for _ in range(size):
                node = q.popleft()
                print(node.keys, end=" ")

                for child in node.children:
                    q.append(child)

            print()
            level += 1


bt = BTree(2)


bt.insert(10)
bt.insert(20)
# bt.insert(30)
# bt.insert(40)
bt.insert(1)
bt.insert(80)
bt.insert(200)
bt.insert(4)
bt.insert(99)
bt.insert(1)
# bt.delete(20)

# bt.insert(50)
# bt.insert(70)
# bt.delete(10)


bt.print_level_wise()
