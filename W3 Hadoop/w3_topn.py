from mrjob.job import MRJob
from mrjob.step import MRStep

class MapReduceTopN(MRJob):
    def mapper(self, _, line):
        if line.startswith('status_id'):
            return
        data = line.split(',')
        status_type = data[1].strip()
        date_part = data[2].strip().split(' ')[0]
        year = date_part.split('/')[-1]
        yield (year, status_type), 1

    def reducer_count(self, key, values):
        yield key[0], (sum(values), key[1])

    def reducer_topN(self, key, values):
        N = 2
        sorted_values = sorted(values, reverse=True)
        yield key, sorted_values[:N]

    def steps(self):
        return [
            MRStep(mapper=self.mapper, reducer=self.reducer_count),
            MRStep(reducer=self.reducer_topN)
        ]

if __name__ == '__main__':
    MapReduceTopN.run()