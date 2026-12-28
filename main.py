import datetime
from dataclasses import dataclass, field
import pandas as pd
import math


class Chapter:
    def __init__(
            self,
            chapter,
            start,
            end
    ):
        self.chapter = chapter
        self.start = start
        self.end = end
        self.count = end - start + 1


@dataclass
class Task:
    chapter: str
    start: int
    end: int
    count: int


@dataclass
class Daily:
    date: datetime.date
    tasks: list[Task] = field(default_factory=list)


def distribute(chapters, start_date, end_date, excluded_days=set(["sun"])):
    # generate dates excluding "excluded_days"
    dates = []
    current_date = start_date
    while current_date <= end_date:
        if current_date.strftime("%a").lower() not in excluded_days:
            dates.append(current_date)
        current_date += datetime.timedelta(days=1)
    # calculate total pages
    total_pages = 0
    for chapter in chapters:
        total_pages += chapter.end - chapter.start + 1
    block_size = math.ceil(total_pages / len(dates))
    # init dailies
    dailies = []
    for date in dates:
        dailies.append(Daily(date=date, tasks=[]))
    # assign a chapter to a date
    for daily in dailies:
        cur_block_size = block_size
        while cur_block_size > 0 and len(chapters) > 0:
            ch = chapters[0]
            if ch.count > cur_block_size:
                daily.tasks.append(Task(
                    chapter=ch.chapter,
                    start=ch.start,
                    end=ch.start + cur_block_size - 1,
                    count=cur_block_size
                ))
                ch.count -= cur_block_size
                ch.start += cur_block_size
                break
            else:
                daily.tasks.append(Task(
                    chapter=ch.chapter,
                    start=ch.start,
                    end=ch.end,
                    count=ch.count
                ))
                cur_block_size -= ch.count
                chapters.pop(0)
    return dailies


def read_input(file_path, sheet_name=0):
    df = pd.read_excel(file_path, sheet_name=sheet_name)
    chapters = []
    for row in zip(df["chapter"], df["start"], df["end"]):
        chapters.append(Chapter(
            chapter=row[0],
            start=row[1],
            end=row[2]
        ))
    return chapters


def write_output(dailies, file_path):
    result = {
        "date": [],
        "chapter": [],
        "start": [],
        "end": [],
        "count": []
    }
    for daily in dailies:
        for task in daily.tasks:
            result["date"].append(daily.date.strftime("%m/%d/%Y"))
            result["chapter"].append(task.chapter)
            result["start"].append(task.start)
            result["end"].append(task.end)
            result["count"].append(task.count)
    pd.DataFrame(result).to_excel(file_path, index=False)


def main():
    chapters = read_input("in.xlsx")
    dailies = distribute(
        chapters=chapters,
        start_date=datetime.date(2026, 12, 1),
        end_date=datetime.date(2026, 12, 8)
    )
    write_output(dailies, "out.xlsx")


main()
