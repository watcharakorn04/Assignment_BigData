from mrjob.job import MRJob
import os

class MRFullJoin(MRJob):
    def mapper(self, _, line):
        if line.startswith('Table'):
            return
        data = line.split(',')
        key = data[1].strip()  # ใช้ status_id (คอลัมน์ที่ 2) เป็น Key
        filename = os.environ.get('map_input_file', '')
        yield key, (filename, line.strip())

    def reducer(self, key, values):
        list1 = []
        list2 = []
        for fname, val in values:
            if 'thailand2' in fname:
                list1.append(val)
            elif 'thailand3' in fname:
                list2.append(val)

        if len(list1) > 0:
            for value1 in list1:
                if len(list2) > 0:
                    for value2 in list2:
                        yield None, (value1 + "," + value2)
                else:
                    yield None, value1
        else:
            for value2 in list2:
                yield None, value2

if __name__ == '__main__':
    MRFullJoin.run()