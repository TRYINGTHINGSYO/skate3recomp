"""Exercise the actual frame row writer without a game image or the renderer."""
import csv
import io
from pathlib import Path
import subprocess
import tempfile


def main():
    source = (Path(__file__).resolve().parents[1] / 'src/skate3_benchmark.cpp').read_text(encoding='utf8')
    begin = source.index('c << (fs.scene_index + 1)')
    writer = source[begin:source.index(';', begin) + 1]
    helper = ''
    if 'std::string CsvField(' in source:
        start = source.index('std::string CsvField(')
        helper = source[start:source.index('\n}', start) + 2]
    code = '''
#include <iostream>
#include <string>
''' + helper + '''
int main(int argc, char** argv) {
  std::string sname(argv[1]);
  auto& c = std::cout;
  struct {
    int scene_index, frame_in_scene, t, dt_ms, render_ms, items_ms, shadow_ms,
        scene_items, drawn_items, shadow_draws, cam_x, cam_y, cam_z;
  } fs{};
  ''' + writer + '''
}
'''
    with tempfile.TemporaryDirectory() as folder:
        cpp = Path(folder) / 'frame.cpp'
        exe = Path(folder) / 'frame'
        cpp.write_text(code, encoding='utf8')
        subprocess.run(['c++', '-std=c++17', str(cpp), '-o', str(exe)], check=True)
        for name in ('stadium', 'Park, east', 'The "bowl"', 'line\nbreak', 'a\rb', '', '雪'):
            data = subprocess.check_output([str(exe), name]).decode('utf8')
            assert list(csv.reader(io.StringIO(data, newline=''))) == [['1', name] + ['0'] * 12], repr(name)
    print('7 frame CSV round trips passed')


if __name__ == '__main__':
    main()
