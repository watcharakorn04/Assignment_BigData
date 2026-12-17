from mrjob.job import MRJob

class MapReduceCount(MRJob):
    def mapper(self, _, line):
        if line.startswith('status_id'):
            return
        data = line.split(',')
        status_type = data[1].strip().lower()
        if status_type == 'photo':
            yield 'Photo', 1
        elif status_type == 'video':
            yield 'Video', 1
        elif status_type == 'link':
            yield 'Link', 1
        elif status_type == 'status':
            yield 'Status', 1

    def reducer(self, key, values):
        yield key, sum(values)

if __name__ == '__main__':
    MapReduceCount.run()