MIN_DEGREE = 3


class Node:
    def __init__(self, t, leaf):
        self.t = t
        self.leaf = leaf
        self.keys = [0] * (2 * t - 1)
        self.children = [None] * (2 * t)
        self.n = 0
        self.next = None  # kept for parity with C code


class BTree:
    def __init__(self, t):
        self.t = t
        self.root = Node(t, True)


# Display tree (inorder)
def display(node):
    if node is None:
        return
    i = 0
    for i in range(node.n):
        if not node.leaf:
            display(node.children[i])
        print(node.keys[i], end=" ")
    if not node.leaf:
        display(node.children[i + 1])


# Search key
def search(node, key):
    i = 0
    while i < node.n and key > node.keys[i]:
        i += 1

    if i < node.n and node.keys[i] == key:
        return True

    if node.leaf:
        return False

    return search(node.children[i], key)


# Split child
def split_child(parent, i, child):
    t = child.t
    new_child = Node(t, child.leaf)
    new_child.n = t - 1

    for j in range(t - 1):
        new_child.keys[j] = child.keys[j + t]

    if not child.leaf:
        for j in range(t):
            new_child.children[j] = child.children[j + t]

    child.n = t - 1

    for j in range(parent.n, i, -1):
        parent.children[j + 1] = parent.children[j]

    parent.children[i + 1] = new_child

    for j in range(parent.n - 1, i - 1, -1):
        parent.keys[j + 1] = parent.keys[j]

    parent.keys[i] = child.keys[t - 1]
    parent.n += 1


# Insert non-full
def insert_non_full(node, key):
    i = node.n - 1

    if node.leaf:
        while i >= 0 and node.keys[i] > key:
            node.keys[i + 1] = node.keys[i]
            i -= 1
        node.keys[i + 1] = key
        node.n += 1
    else:
        while i >= 0 and node.keys[i] > key:
            i -= 1
        i += 1

        if node.children[i].n == 2 * node.t - 1:
            split_child(node, i, node.children[i])
            if node.keys[i] < key:
                i += 1
        insert_non_full(node.children[i], key)


# Insert key
def insert(btree, key):
    root = btree.root

    if root.n == 2 * btree.t - 1:
        new_root = Node(btree.t, False)
        new_root.children[0] = root
        split_child(new_root, 0, root)
        insert_non_full(new_root, key)
        btree.root = new_root
    else:
        insert_non_full(root, key)


# Delete helpers
def find_key(node, key):
    idx = 0
    while idx < node.n and node.keys[idx] < key:
        idx += 1
    return idx


def remove_from_leaf(node, idx):
    for i in range(idx + 1, node.n):
        node.keys[i - 1] = node.keys[i]
    node.n -= 1


def get_predecessor(node, idx):
    curr = node.children[idx]
    while not curr.leaf:
        curr = curr.children[curr.n]
    return curr.keys[curr.n - 1]


def borrow_from_prev(node, idx):
    child = node.children[idx]
    sibling = node.children[idx - 1]

    for i in range(child.n - 1, -1, -1):
        child.keys[i + 1] = child.keys[i]

    if not child.leaf:
        for i in range(child.n, -1, -1):
            child.children[i + 1] = child.children[i]

    child.keys[0] = node.keys[idx - 1]

    if not child.leaf:
        child.children[0] = sibling.children[sibling.n]

    node.keys[idx - 1] = sibling.keys[sibling.n - 1]

    child.n += 1
    sibling.n -= 1


def borrow_from_next(node, idx):
    child = node.children[idx]
    sibling = node.children[idx + 1]

    child.keys[child.n] = node.keys[idx]

    if not child.leaf:
        child.children[child.n + 1] = sibling.children[0]

    node.keys[idx] = sibling.keys[0]

    for i in range(1, sibling.n):
        sibling.keys[i - 1] = sibling.keys[i]

    if not sibling.leaf:
        for i in range(1, sibling.n + 1):
            sibling.children[i - 1] = sibling.children[i]

    child.n += 1
    sibling.n -= 1


def merge(node, idx):
    child = node.children[idx]
    sibling = node.children[idx + 1]

    child.keys[child.n] = node.keys[idx]

    for i in range(sibling.n):
        child.keys[i + child.n + 1] = sibling.keys[i]

    if not child.leaf:
        for i in range(sibling.n + 1):
            child.children[i + child.n + 1] = sibling.children[i]

    for i in range(idx + 1, node.n):
        node.keys[i - 1] = node.keys[i]

    for i in range(idx + 2, node.n + 1):
        node.children[i - 1] = node.children[i]

    child.n += sibling.n + 1
    node.n -= 1


def fill(node, idx):
    if idx != 0 and node.children[idx - 1].n >= node.t:
        borrow_from_prev(node, idx)
    elif idx != node.n and node.children[idx + 1].n >= node.t:
        borrow_from_next(node, idx)
    else:
        if idx != node.n:
            merge(node, idx)
        else:
            merge(node, idx - 1)


def delete_key_helper(node, key):
    idx = find_key(node, key)

    if idx < node.n and node.keys[idx] == key:
        if node.leaf:
            remove_from_leaf(node, idx)
        else:
            pred = get_predecessor(node, idx)
            node.keys[idx] = pred
            delete_key_helper(node.children[idx], pred)
    else:
        if node.leaf:
            print(f"Key {key} not found in the B+ tree.")
            return

        is_last = idx == node.n

        if node.children[idx].n < node.t:
            fill(node, idx)

        if is_last and idx > node.n:
            delete_key_helper(node.children[idx - 1], key)
        else:
            delete_key_helper(node.children[idx], key)


def delete_key(btree, key):
    root = btree.root
    delete_key_helper(root, key)

    if root.n == 0 and not root.leaf:
        btree.root = root.children[0]


# ---------------- MAIN ----------------
if __name__ == "__main__":
    btree = BTree(MIN_DEGREE)

    for val in [2, 4, 7, 10, 17, 21, 28]:
        insert(btree, val)

    print("B+ Tree after insertion:", end=" ")
    display(btree.root)
    print()

    key = 17
    print(f"Key {key} found:", search(btree.root, key))

    delete_key(btree, key)

    print("B+ Tree after deletion:", end=" ")
    display(btree.root)
    print()

    print(f"Key {key} found:", search(btree.root, key))
