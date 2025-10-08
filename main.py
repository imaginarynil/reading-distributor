import datetime
from dataclasses import dataclass, field
import pandas as pd
import math

class Chapter:
    def __init__(
            self,
            chapter_num,
            page_count,
            start_page
    ):
        self.chapter_num = chapter_num
        self.page_count = page_count
        self.start_page = start_page
        self.available_page_count = page_count - start_page + 1

@dataclass
class ReadingTask:
    chapter_num: int
    page_start: int
    page_end: int
    page_count: int

@dataclass
class DailyTaskCollection:
    date: datetime.date
    tasks: list[ReadingTask] = field(default_factory=list)

"""
 TODO:
 - refactor to a function
 - use start page and end page, offset using start page
 - create a cli
"""

def main():
    chapter_page_counts = [
        [19, 24, 3],
        [20, 27, 1],
        [21, 37, 1],
        [22, 19, 1],
        [23, 19, 1],
        [24, 29, 1],
        [25, 13, 1],
        [26, 26, 1],
        [27, 31, 1],
    ]
    chapters = []
    # inputs
    start_date = datetime.date(2025, 4, 28)
    end_date = datetime.date(2025, 4, 30)
    for i in chapter_page_counts:
        chapters.append(Chapter(
            chapter_num=i[0],
            page_count=i[1],
            start_page=i[2]
        ))
    dailies = []
    timedelta = end_date - start_date
    day_count = timedelta.days + 1
    for i in range(day_count):
        dailies.append(DailyTaskCollection(start_date + datetime.timedelta(days=i)))
    total_work = 0
    for chapter in chapters:
        total_work += chapter.page_count - chapter.start_page + 1
    block_size = math.ceil(total_work / day_count)
    for daily in dailies:
        current_block_size = block_size
        while current_block_size > 0 and len(chapters) > 0:
            current_chapter = chapters[0]
            if current_chapter.available_page_count > current_block_size:
                current_chapter.available_page_count -= current_block_size
                daily.tasks.append(ReadingTask(
                    chapter_num=current_chapter.chapter_num,
                    page_start=current_chapter.start_page,
                    page_end=current_chapter.start_page + current_block_size - 1,
                    page_count=current_block_size
                ))
                current_chapter.start_page += current_block_size
                current_block_size = 0
            elif current_chapter.available_page_count <= current_block_size and current_chapter.available_page_count > 0:
                daily.tasks.append(ReadingTask(
                    chapter_num=current_chapter.chapter_num,
                    page_start=current_chapter.start_page,
                    page_end=current_chapter.page_count,
                    page_count=current_chapter.page_count - current_chapter.start_page + 1
                ))
                current_block_size -= current_chapter.available_page_count
                current_chapter.available_page_count = 0
                chapters.pop(0)
    result = {
        "dates": [],
        "chapters": [],
        "page_start": [],
        "page_end": [],
        "page_count": []
    }
    for daily in dailies:
        for task in daily.tasks:
            result["dates"].append(daily.date.strftime("%Y/%m/%d"))
            result["chapters"].append(task.chapter_num)
            result["page_start"].append(task.page_start)
            result["page_end"].append(task.page_end)
            result["page_count"].append(task.page_count)
    pd.DataFrame(result).to_csv("out.csv", index=False)

main()