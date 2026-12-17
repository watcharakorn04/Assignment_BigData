from mrjob.job import MRJob

class MapReduceBinning(MRJob):
    def mapper(self, _, line):
        if line.startswith('status_id'):
            return
        data = line.split(',')
        status_type = data[1].strip()
        date_part = data[2].strip().split(' ')[0]
        year = date_part.split('/')[-1]
        if year == '2018':
            yield status_type, line.strip()

if __name__ == '__main__':
    MapReduceBinning.run()