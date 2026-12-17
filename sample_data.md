# recursion

a recursive function solves a problem by calling itself on a smaller version of the same problem. it starts by checking for a base case, where it can return an answer directly. otherwise, it makes a recursive call and uses that result to compute its own answer. each call needs to move toward a base case so the process eventually stops.

## counting files in nested folders

for example, to count the files in a folder tree, count the files in the current folder and call the same function for each subfolder. a folder with no subfolders is a base case because its file count is already known. as the calls return, each folder adds the counts from its subfolders, and the starting folder returns the total for the whole tree.
