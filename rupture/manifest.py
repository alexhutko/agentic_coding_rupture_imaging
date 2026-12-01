"""Print named catalog events in priority order for Slurm and local workers."""
import argparse
import re
from .catalog import event_keys, events


def identities(rows):
    return {key: (row["id"], row["event_name"]) for row in rows for key in event_keys(row)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--set',choices=['development','catalog','all'],default='catalog')
    p.add_argument('--ids',action='store_true',help='print bare USGS IDs instead of the full names')
    p.add_argument('--lookup',metavar='EVENT',help='look up a single event by name, reference, ID or alias')
    p.add_argument('--pair',action='store_true',help='emit the stable ID and directory name for a batch worker')
    args=p.parse_args()
    catalog=events()
    if args.lookup:
        match=identities(catalog).get(args.lookup)
        if match is None:
            if not args.pair or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*',args.lookup):
                p.error('unknown catalog event '+args.lookup)
            match=(args.lookup,args.lookup)  # A custom worker can also accept its own IDs.
        if args.pair:
            print(*match,sep='\t')
        else:
            print(match[0 if args.ids else 1])
        return
    for event in sorted(catalog,key=lambda row:(-row['mag'],row['utc'])):
        if args.set=='all' or ((args.set=='development')==bool(event['reference'])):
            print(event['id' if args.ids else 'event_name'])


if __name__=='__main__':main()
