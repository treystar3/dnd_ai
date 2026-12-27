import sys
tree = sys.argv[1]; sys.path[:0] = [tree, tree + "/tools/sim"]
import os; os.chdir(tree)
import simlib; simlib.install(simlib.Stub("warrior", 1))
from engine import data_check
for x in data_check.check(): print("-", x)
