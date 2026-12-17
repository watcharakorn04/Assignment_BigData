from mrjob.job import MRJob

class MapReduceDistinct(MRJob):
    def mapper(self, _, line):
        if line.startswith('status_id'):
            return
        data = line.split(',')
        date = data[2].strip().split(' ')[0]
        year = date.split('/')[-1]
        if year == '2018':
            yield date, None

    def reducer(self, key, values):
        yield key, None

if __name__ == '__main__':
    MapReduceDistinct.run()