class Node:
    def __init__(self):
        self.next = [None] *26  
        self.flag = False        

    def contains(self, char):
        return self.next[ord(char) - ord('a')] is not None

    def put(self, char, node):
        self.next[ord(char) - ord('a')] = node

    def get(self, char):
        return self.next[ord(char) - ord('a')]


class Trie:
    def __init__(self):
        self.root = Node()

    def insert(self, word):
        node = self.root

        for char in word:
            if not node.contains(char):
                node.put(char, Node())
            node = node.get(char)   

        node.flag = True

    def search(self,word):
        node = self.root
        for char in word:
            if not node.contains(char):
                return False
            
            node = node.get(char)
            
        return node.flag

    def startsWith(self,word):
        node = self.root

        for char in word:
            if not node.contains(char):
                return False
            node = node.get(char)
        return True

    def delete(self, word):
        node = self.root

        for char in word:
            if not node.contains(char):
                node.put(char, Node())
            node = node.get(char)   

        node.flag = False




        

trie = Trie()
# string = "a computer is an electronic device that takes in data processes it quickly and gives us useful results making tasks like work learning and entertainment much easier and faster"
# words=string.split()
# # print(a)
# for word in words:
    # print("INserted ->",word)
trie.insert("word")
trie.insert("apple")
print(trie.search("word"))
trie.delete("word")
print(trie.search("word"))


# print(trie.search("processes"))
# print(trie.startsWith("ele"))
# print(ord('d') - ord('a'))