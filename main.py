import datetime
from dataclasses import dataclass, field
import pandas as pd
import math
import argparse
import logging
import os
import sys

logging.basicConfig(level=logging.INFO)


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


def create_daily(chapters, block_size, date):
    daily = Daily(date=date, tasks=[])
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
    return daily


def distribute_top_down(chapters, start_date, end_date, excluded_days={"sun"}):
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
        total_pages += chapter.count
    block_size = math.ceil(total_pages / len(dates))
    # init dailies
    dailies = []
    for date in dates:
        dailies.append(create_daily(chapters, block_size, date))
    return dailies


def distribute_bottom_up(chapters, start_date, block_size, excluded_days={"sun"}):
    dailies = []
    while len(chapters) > 0:
        dailies.append(create_daily(chapters, block_size, None))
    current_date = start_date
    for daily in dailies:
        while current_date.strftime("%a").lower() in excluded_days:
            current_date += datetime.timedelta(days=1)
        daily.date = current_date
        current_date += datetime.timedelta(days=1)
    return dailies


def read_input(file_path):
    df_dict = pd.read_excel(file_path, sheet_name=None)
    chapters_dict = {}
    for key, df in df_dict.items():
        chapters = []
        for row in zip(df["chapter"], df["start"], df["end"]):
            chapters.append(Chapter(
                chapter=row[0],
                start=row[1],
                end=row[2]
            ))
        chapters_dict[key] = chapters
    return chapters_dict


def write_output(dailies_dict, file_path):
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        for key, dailies in dailies_dict.items():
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
            pd.DataFrame(result).to_excel(writer, index=False, sheet_name=key)


def get_date_from_str(date_str):
    tokens = date_str.split("/")
    return datetime.date(int(tokens[2]), int(tokens[0]), int(tokens[1]))


INVALID_DATE_ERR_MSG = "invalid date. date format should be month/day/year."


def main():
    # read input
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file_path", help="input file path")
    parser.add_argument("start_date", help="first reading date. date format is month/day/year.")
    parser.add_argument("-e", "--end_date", help="last reading date. date format is month/day/year.")
    parser.add_argument("-o", "--output", help="custom output file path")
    parser.add_argument("-ex", "--exclude", nargs="+", help="exclude certain days. day format is the first 3 letters, e.g., \"sun\" and \"sat\".")
    parser.add_argument("-np", "--npage", type=int, help="number of pages to read daily")
    args = parser.parse_args()
    if not os.path.isfile(args.input_file_path):
        logging.error(f"{args.input_file_path} is not a file")
        sys.exit(1)
    try:
        start_date = get_date_from_str(args.start_date)
    except:
        logging.error(INVALID_DATE_ERR_MSG)  # can be an invalid date, e.g. 30/2/2026
        sys.exit(1)
    end_date = None
    if not args.npage:
        try:
            end_date = get_date_from_str(args.end_date)
        except:
            logging.error(INVALID_DATE_ERR_MSG)  # can be an invalid date, e.g. 30/2/2026
            sys.exit(1)
        if start_date > end_date:
            logging.error("start date cannot be later than end date")
            sys.exit(1)
    output_file_path = args.output if args.output else "out.xlsx"
    excluded_days = {"sun"}
    if args.exclude:
        excluded_days = set(args.exclude)
    # if excluded_days include all days
    days_set = frozenset(["sun", "mon", "tue", "wed", "thu", "fri", "sat"])
    if len(days_set.intersection(excluded_days)) == len(days_set):
        logging.error("cannot exclude all days. include at least 1 day.")
        sys.exit(1)
    try:
        chapters_dict = read_input(args.input_file_path)
    except:
        logging.error("invalid input")
        sys.exit(1)
    # process chapters
    dailies_dict = {}
    if args.npage:
        for key, chapters in chapters_dict.items():
            dailies_dict[key] = distribute_bottom_up(
                chapters=chapters,
                start_date=start_date,
                block_size=args.npage,
                excluded_days=excluded_days
            )
    else:
        for key, chapters in chapters_dict.items():
            dailies_dict[key] = distribute_top_down(
                chapters=chapters,
                start_date=start_date,
                end_date=end_date,
                excluded_days=excluded_days
            )
    # output result
    try:
        write_output(dailies_dict, output_file_path)
    except PermissionError as e:
        logging.error(e)
    logging.info(f"created {output_file_path}")


# https://stackoverflow.com/questions/21981820/creating-multiple-excel-worksheets-using-data-from-a-pandas-dataframe

main()
