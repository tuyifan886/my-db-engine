"""哈希索引模块"""

class HashIndex:
    """哈希索引"""
    def __init__(self, table, column):
        self.column = column
        self.index = {}

        for i, row in enumerate(table.rows):
            key = row.get(column)
            if key is not None:
                if key not in self.index:
                    self.index[key] = []
                self.index[key].append(i)

    def lookup(self, value):
        return self.index.get(value, [])

def create_index(table, column):
    return HashIndex(table, column)

def query_with_index(table, index, column, value):
    row_indexes = index.lookup(value)
    return [table.rows[i] for i in row_indexes]

def query_without_index(table, column, value):
    results = []
    for row in table.rows:
        if row.get(column) == value:
            results.append(row)
    return results