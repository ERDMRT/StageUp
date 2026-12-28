import { Paper, Stack, Typography } from "@mui/material";

export function BoardPlaceholderPage() {
  return (
    <Paper
      elevation={0}
      sx={{ p: 4, border: "1px solid", borderColor: "divider", borderRadius: 3 }}
    >
      <Stack spacing={1}>
        <Typography variant="h5">Kanban Panosu</Typography>
        <Typography color="text.secondary">
          Başvuru sürükle-bırak panosu K5-03 kartıyla eklenecektir.
        </Typography>
      </Stack>
    </Paper>
  );
}
