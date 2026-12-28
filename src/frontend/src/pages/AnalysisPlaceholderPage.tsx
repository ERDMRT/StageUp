import { Paper, Stack, Typography } from "@mui/material";

export function AnalysisPlaceholderPage() {
  return (
    <Paper
      elevation={0}
      sx={{ p: 4, border: "1px solid", borderColor: "divider", borderRadius: 3 }}
    >
      <Stack spacing={1}>
        <Typography variant="h5">İlan Analizi</Typography>
        <Typography color="text.secondary">
          İlan analizi ve uyum skoru ekranı K5-04 kartıyla eklenecektir.
        </Typography>
      </Stack>
    </Paper>
  );
}
