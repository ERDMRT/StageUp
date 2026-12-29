import { Box, Skeleton, Stack, Typography } from "@mui/material";
import { useEffect, useState } from "react";
import { fetchApplicationHistory } from "../../api/applications";
import { KANBAN_COLUMNS, STATUS_LABEL_MAP } from "../../constants/applicationStatus";
import type { ApplicationStatus, StatusHistoryEntry } from "../../types/api";
import { formatDateTime } from "../../utils/date";

function describeChange(entry: StatusHistoryEntry): string {
  const target = STATUS_LABEL_MAP[entry.to_status];
  return entry.from_status
    ? `${STATUS_LABEL_MAP[entry.from_status]} → ${target}`
    : `${target} (ilk kayıt)`;
}

function accentColor(status: ApplicationStatus): string | undefined {
  return KANBAN_COLUMNS.find((column) => column.status === status)?.accentColor;
}

export function StatusTimeline({ applicationId }: { applicationId: number }) {
  const [entries, setEntries] = useState<StatusHistoryEntry[] | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let active = true;
    fetchApplicationHistory(applicationId)
      .then((history) => active && setEntries(history))
      .catch(() => active && setFailed(true));
    return () => {
      active = false;
    };
  }, [applicationId]);

  if (failed) {
    return (
      <Typography variant="body2" color="text.secondary">
        Durum geçmişi yüklenemedi.
      </Typography>
    );
  }
  if (!entries) {
    return <Skeleton variant="rounded" height={96} />;
  }

  return (
    <Stack component="ol" aria-label="Durum geçmişi" sx={{ listStyle: "none", m: 0, p: 0 }}>
      {entries.map((entry, index) => {
        const isLast = index === entries.length - 1;
        return (
          <Stack component="li" key={entry.id} direction="row" spacing={1.5}>
            <Stack alignItems="center" aria-hidden="true">
              <Box
                sx={{
                  width: 12,
                  height: 12,
                  mt: 0.6,
                  borderRadius: "50%",
                  flexShrink: 0,
                  bgcolor: accentColor(entry.to_status),
                }}
              />
              {!isLast && <Box sx={{ width: 2, flexGrow: 1, bgcolor: "divider", mt: 0.6 }} />}
            </Stack>
            <Box sx={{ pb: isLast ? 0 : 2.5 }}>
              <Typography variant="subtitle2">{describeChange(entry)}</Typography>
              <Typography variant="caption" color="text.secondary">
                {formatDateTime(entry.changed_at)}
              </Typography>
            </Box>
          </Stack>
        );
      })}
    </Stack>
  );
}
