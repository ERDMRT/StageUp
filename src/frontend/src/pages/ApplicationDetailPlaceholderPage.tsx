import { Button, Paper, Stack, Typography } from "@mui/material";
import { Link as RouterLink, useParams } from "react-router-dom";

export function ApplicationDetailPlaceholderPage() {
  const { id } = useParams();

  return (
    <Paper
      elevation={0}
      sx={{ p: 4, border: "1px solid", borderColor: "divider", borderRadius: 3 }}
    >
      <Stack spacing={2} alignItems="flex-start">
        <Typography variant="h5">Başvuru Detayı #{id}</Typography>
        <Typography color="text.secondary">
          Başvuru düzenleme formu, durum geçmişi zaman çizelgesi ve yaklaşan
          mülakatlar bileşeni K4-05 kartı kapsamında bu rotaya eklenecektir.
        </Typography>
        <Button component={RouterLink} to="/" variant="outlined">
          Panoya Dön
        </Button>
      </Stack>
    </Paper>
  );
}
