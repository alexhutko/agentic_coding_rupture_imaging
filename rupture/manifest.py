"""Print one immutable catalog ID per line in priority order for Slurm and local workers."""
import argparse
from .catalog import events


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--set',choices=['development','catalog','all'],default='catalog')
    args=p.parse_args()
    for event in sorted(events(),key=lambda row:(-row['mag'],row['utc'])):
        if args.set=='all' or ((args.set=='development')==bool(event['reference'])):
            print(event['id'])


if __name__=='__main__':main()
