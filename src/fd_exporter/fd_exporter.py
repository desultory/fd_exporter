from prometheus_exporter import Exporter, Metric

from pathlib import Path


class FDExporter(Exporter):
    """ File descriptor exporter class for prometheus metrics.
    Tracks the total number of file descriptors used by user
    """
    def __init__(self, *args, **kwargs):
        kwargs['listen_port'] = kwargs.pop('listen_port', 9807)
        super().__init__(no_config_file=True, *args, **kwargs)

    async def get_metrics(self, label_filter={}):
        """ Get file descriptor metrics, grouped by uid """
        metric_list = await super().get_metrics(label_filter=label_filter)

        fds = {}
        max_fds = {}

        for proc in Path('/proc').glob('[0-9]*'):
            try:
                uid = proc.stat().st_uid
                fd_count = len(list((proc / 'fd').iterdir()))
                fds[uid] = fds.get(uid, 0) + fd_count

                if uid not in max_fds:
                    with open(proc / 'limits', 'r') as limits_file:
                        for line in limits_file:
                            if line.startswith('Max open files'):
                                parts = line.split()
                                if len(parts) >= 4:
                                    max_fds[uid] = int(parts[3])
                                break

            except (PermissionError, FileNotFoundError) as e:
                self.logger.warning(f"Could not access /proc/{proc.name}: {e}")
                continue

        for uid, count in fds.items():
            metric = Metric(
                name="fd_used_total",
                value=count,
                metric_type="gauge",
                help="Total number of file descriptors used by user",
                labels={'uid': str(uid)},
                logger=self.logger
            )
            metric_list.append(metric)

        for uid, max_count in max_fds.items():
            metric = Metric(
                name="fd_max_total",
                value=max_count,
                metric_type="gauge",
                help="Maximum number of file descriptors allowed for user",
                labels={'uid': str(uid)},
                logger=self.logger
            )
            metric_list.append(metric)

        self.logger.debug(f"Got metrics: {metric_list}")
        self.metrics = metric_list
        return metric_list
