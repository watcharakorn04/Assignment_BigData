from mrjob.job import MRJob

class MapReduceSorting(MRJob):
    def mapper(self, _, line):
        if line.startswith('status_id'):
            return
        data = line.split(',')
        date_part = data[2].strip().split(' ')[0]
        year = date_part.split('/')[-1]
        num_reactions = int(data[3].strip())
        if num_reactions > 3000:
            yield year, num_reactions

    def reducer(self, key, values):
        sorted_list = sorted(list(values))
        yield key, sorted_list

if __name__ == '__main__':
    MapReduceSorting.run()