"""Подготовить зависимость ЛР3 и применить только дополнения для клиента ЛР4."""
import argparse
import io
from pathlib import Path, PurePosixPath
import subprocess
import tarfile


SOURCE = "76ff7908860f5713ec12ddb889a9982571823f1c"
PREFIX = "students/K3339/Kolpakov_Artem/laboratory_work_3"
PATCH = Path(__file__).resolve().parents[1] / "backend" / "lab3.patch"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path(__file__).resolve().parents[5])
    args = parser.parse_args()
    repository = args.repository.resolve()

    def git(*arguments, **kwargs):
        return subprocess.run(["git", "-C", str(repository), *arguments], **kwargs)

    if not git("rev-parse", "--git-dir", capture_output=True).returncode == 0:
        parser.error("Запустите команду в клоне Git-репозитория.")
    target = repository / PREFIX
    if not (target / "manage.py").is_file():
        if git("cat-file", "-e", f"{SOURCE}:{PREFIX}/manage.py", capture_output=True).returncode:
            git("fetch", "https://github.com/Brondee/ITMO-WebDev.git", "lab3", check=True)
        archive = git("archive", SOURCE, "--", PREFIX, check=True, capture_output=True).stdout
        with tarfile.open(fileobj=io.BytesIO(archive)) as source:
            entries = []
            for entry in source.getmembers():
                path = PurePosixPath(entry.name)
                if path.is_absolute() or ".." in path.parts:
                    parser.error("Архив содержит путь вне каталога ЛР3.")
                if entry.isdir():
                    continue
                if not path.is_relative_to(PurePosixPath(PREFIX)):
                    parser.error("Архив содержит путь вне каталога ЛР3.")
                if not entry.isfile():
                    parser.error("В архиве ожидались только обычные файлы.")
                destination = repository.joinpath(*path.parts)
                data = source.extractfile(entry).read()
                if destination.exists() and destination.read_bytes() != data:
                    parser.error(f"Существующий файл сохранён без изменений: {destination}")
                entries.append((destination, data))
            for destination, data in entries:
                destination.parent.mkdir(parents=True, exist_ok=True)
                if not destination.exists():
                    destination.write_bytes(data)

    # Повторный запуск ничего не меняет. При конфликте пользовательские файлы не затираются.
    already_applied = git("apply", "--reverse", "--check", str(PATCH), capture_output=True)
    if already_applied.returncode:
        compatible = git("apply", "--check", str(PATCH), capture_output=True, text=True)
        if compatible.returncode:
            parser.error("ЛР3 содержит несовместимые изменения; файлы не изменены.\n" + compatible.stderr)
        git("apply", str(PATCH), check=True)

    # ЛР3 — локальная зависимость; не добавляем её повторно в PR ЛР4.
    exclude = Path(git("rev-parse", "--git-path", "info/exclude", check=True, capture_output=True, text=True).stdout.strip())
    if not exclude.is_absolute():
        exclude = repository / exclude
    previous = exclude.read_text() if exclude.exists() else ""
    rule = f"/{PREFIX}/"
    if rule not in previous.splitlines():
        exclude.parent.mkdir(parents=True, exist_ok=True)
        exclude.write_text(previous.rstrip() + "\n\n# Локальная зависимость клиента ЛР4\n" + rule + "\n")
    print(f"Сервер ЛР3 готов: {target}")
    print("Установите его requirements.txt в окружение Python 3.9/3.10.")


if __name__ == "__main__":
    main()
