from os import listdir
from os.path import join as path_join
from pathlib import Path
from click import group, argument, option
from tqdm import tqdm
from pydub import AudioSegment

from mutagen.mp3 import MP3
from mutagen.easyid3 import EasyID3


@group()
def main():
    pass


def fix_encoding(string: str):  # Converts 'Ïðàíêåð' to 'Пранкер'
    # return string.encode('latin1', errors = 'ignore').decode('windows-1251')
    try:
        return string.encode('latin1').decode('windows-1251')
    except UnicodeEncodeError:
        return string
        # raise ValueError(f'Can\'t encode: {string}')



@main.command()
@argument('path', type = str)
@option('-m', '--mime', is_flag = True)
@option('-d', '--dashed', is_flag = True)
@option('-b', '--book', type = str)
def fix(path: str, mime: bool, dashed: bool, book: str):
    # print(fix_encoding('Привет мир'))
    # for file in listdir(path):

    # items = [listdir(path)[773], listdir(path)[774 + 98]]
    # print(items)
    # dd

    # bar = tqdm(listdir(path)[(774 + 99):])
    files = listdir(path)
    bar = tqdm(files)

    n_files = len(files) if book else None
    i_files = 1

    for file in bar:
        file = path_join(path, file)

        if book:
            mp3 = MP3(file, ID3 = EasyID3)

            mp3['title'] = f'{book} {i_files:02d} / {n_files} {(i_files / n_files * 100):06.2f}%'

            i_files += 1
        elif dashed:
            mp3 = MP3(file, ID3 = EasyID3)
            name = Path(file).stem

            mp3['title'] = [name.replace('-', ' ').capitalize()]
            mp3['genre'] = ['Other']
            mp3['date'] = ['2024']
        elif mime:
            # opus = AudioSegment.from_file(file)
            # opus.export(file, format = 'mp3')

            mp3 = MP3(file, ID3 = EasyID3)
            name = Path(file).stem

            title = name.split('. ', maxsplit = 1)[-1].split(' - ')[0]
            artist = name.split(' - ')[-1]

            if title == artist:
                artist = '314 кабинет'

            mp3['title'] = [title]
            mp3['artist'] = [artist]
            mp3['genre'] = ['Other']
            mp3['date'] = ['2013']
        else:
            mp3 = MP3(file)

            try:
                title = mp3['title'][0]
                artist = mp3['artist'][0]
            except KeyError:
                artist = 'Неизвестен'

            mp3['title'] = [fix_encoding(title)]
            mp3['artist'] = [fix_encoding(artist)]

        bar.set_description(f'{mp3["title"][0]} by {mp3.get("artist", [])[0]}')
        mp3.save()

        # print(title.encode('windows-1251'), artist)
        # print('Пранкер'.encode('windows-1251'))
        # print('Пранкер'.encode('utf-8').decode('windows-1251'))
        # foo = [i for i in artist.encode('utf-8')]
        # foo = artist.encode('utf-8')
        # print(artist.encode('latin1').decode('windows-1251'))
        # bar = [i for i in 'Пранкер'.encode('utf-8')]
        # print(foo, bar, [i - j for i, j in zip(foo, bar)])
        # print(artist, bytes([byte for i, byte in enumerate(artist.encode('utf-8')) if i % 2 > 0]).decode('windows-1251'))


if __name__ == '__main__':
    main()
