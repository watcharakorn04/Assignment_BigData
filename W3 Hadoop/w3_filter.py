from mrjob.job import MRJob

class MapReduceFilter(MRJob):
    def mapper(self, _, line):
        if line.startswith('status_id'):
            return
        data = line.split(',')
        status_type = data[1].strip()
        date_part = data[2].strip().split(' ')[0]
        year = date_part.split('/')[-1]
        num_reactions = int(data[3].strip())
        if year == '2018' and num_reactions > 2000:
            yield status_type, num_reactions

if __name__ == '__main__':
    MapReduceFilter.run()