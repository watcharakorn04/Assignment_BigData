from mrjob.job import MRJob

class MapReduceInvertedIndex(MRJob):
    def mapper(self, _, line):
        if line.startswith('status_id'):
            return
        data = line.split(',')
        status_type = data[1].strip()
        num_reactions = int(data[3].strip())
        yield status_type, num_reactions

    def reducer(self, key, values):
        val_list = []
        for v in values:
            val_list.append(v)
        yield key, val_list

if __name__ == '__main__':
    MapReduceInvertedIndex.run()