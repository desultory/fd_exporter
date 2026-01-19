#!/usr/bin/env python3

from fd_exporter import FDExporter
from zenlib.util import get_kwargs
from prometheus_exporter import DEFAULT_EXPORTER_ARGS


def main():
    kwargs = get_kwargs(package=__package__, description='File Descriptor Exporter for Prometheus',
                        arguments=DEFAULT_EXPORTER_ARGS)

    exporter = FDExporter(**kwargs)
    exporter.start()


if __name__ == '__main__':
    main()
