import EventAvailableOutlinedIcon from "@mui/icons-material/EventAvailableOutlined";
import { Box, Link, Paper, Stack, Typography } from "@mui/material";
import { useEffect, useState } from "react";
import { Link as RouterLink } from "react-router-dom";
import { fetchUpcomingInterviews } from "../../api/applications";
import type { Application } from "../../types/api";
import { describeDaysLeft, formatDateTime } from "../../utils/date";

interface UpcomingInterviewsProps {
  /** Değişince liste yeniden yüklenir; ör. bir kart Ret'e taşınınca mülakatı listeden çıkar. */
  refreshKey: number;
}

export function UpcomingInterviews({ refreshKey }: UpcomingInterviewsProps) {
  const [interviews, setInterviews] = useState<Application[] | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let active = true;
    fetchUpcomingInterviews()
      .then((items) => {
        if (!active) return;
        setInterviews(items);
        setFailed(false);
      })
      .catch(() => active && setFailed(true));
    return () => {
      active = false;
    };
  }, [refreshKey]);

  if (!failed && !interviews) return null;

  return (
    <Paper
      elevation={0}
      sx={{ px: 2.25, py: 1.75, borderRadius: 2.5, border: "1px solid", borderColor: "divider" }}
    >
      <Stack direction="row" spacing={1} alignItems="center">
        <EventAvailableOutlinedIcon sx={{ fontSize: 19, color: "warning.main" }} />
        <Typography variant="subtitle2">Yaklaşan Mülakatlar</Typography>
      </Stack>
      <InterviewList interviews={interviews} failed={failed} />
    </Paper>
  );
}

function InterviewList({
  interviews,
  failed,
}: {
  interviews: Application[] | null;
  failed: boolean;
}) {
  if (failed || !interviews) {
    return (
      <Typography variant="body2" color="text.secondary" sx={{ mt: 0.75 }}>
        Yaklaşan mülakatlar yüklenemedi.
      </Typography>
    );
  }
  if (interviews.length === 0) {
    return (
      <Typography variant="body2" color="text.secondary" sx={{ mt: 0.75 }}>
        Yaklaşan mülakatın yok. Mülakat tarihini kartın Detay sayfasından ekleyebilirsin.
      </Typography>
    );
  }
  return (
    <Box
      component="ol"
      aria-label="Yaklaşan mülakatlar"
      sx={{
        listStyle: "none",
        m: 0,
        mt: 1.25,
        p: 0,
        display: "grid",
        gridTemplateColumns: "repeat(auto-fill, minmax(min(260px, 100%), 1fr))",
        gap: 1.25,
      }}
    >
      {interviews.map((item) => (
        <Box
          component="li"
          key={item.id}
          sx={{
            p: 1.5,
            borderRadius: 2,
            bgcolor: "#FFFBEB",
            border: "1px solid #FDE68A",
            overflowWrap: "anywhere",
          }}
        >
          <Typography variant="subtitle2">{item.company}</Typography>
          <Typography variant="body2" color="text.secondary">
            {item.position}
          </Typography>
          {item.interview_at && (
            <Typography variant="caption" sx={{ display: "block", color: "#92400E", fontWeight: 600 }}>
              {formatDateTime(item.interview_at)} ({describeDaysLeft(item.interview_at)})
            </Typography>
          )}
          <Link
            component={RouterLink}
            to={`/applications/${item.id}`}
            variant="caption"
            fontWeight={600}
            underline="hover"
            aria-label={`${item.company} mülakatının detayı`}
            sx={{ color: "secondary.dark" }}
          >
            Detay
          </Link>
        </Box>
      ))}
    </Box>
  );
}
