import AutoAwesomeOutlinedIcon from "@mui/icons-material/AutoAwesomeOutlined";
import CalendarTodayOutlinedIcon from "@mui/icons-material/CalendarTodayOutlined";
import DragIndicatorIcon from "@mui/icons-material/DragIndicator";
import MoreVertIcon from "@mui/icons-material/MoreVert";
import OpenInNewIcon from "@mui/icons-material/OpenInNew";
import {
  Box,
  Card,
  CardContent,
  Chip,
  Divider,
  IconButton,
  Link,
  Menu,
  MenuItem,
  Stack,
  Tooltip,
  Typography,
} from "@mui/material";
import { useDraggable } from "@dnd-kit/core";
import { CSS } from "@dnd-kit/utilities";
import { useState, type MouseEvent } from "react";
import { Link as RouterLink } from "react-router-dom";
import { KANBAN_COLUMNS } from "../../constants/applicationStatus";
import type { Application, ApplicationStatus } from "../../types/api";

interface ApplicationCardProps {
  application: Application;
  onMoveStatus?: (applicationId: number, targetStatus: ApplicationStatus) => void;
  isOverlay?: boolean;
}

export function ApplicationCard({
  application,
  onMoveStatus,
  isOverlay = false,
}: ApplicationCardProps) {
  const [menuAnchor, setMenuAnchor] = useState<HTMLElement | null>(null);
  const { attributes, listeners, setNodeRef, transform, isDragging } = useDraggable({
    id: application.id,
    data: { application },
    disabled: isOverlay,
  });

  const style = transform
    ? { transform: CSS.Translate.toString(transform) }
    : undefined;

  const isTerminal =
    application.status === "offer" || application.status === "rejected";

  function handleMenuOpen(event: MouseEvent<HTMLButtonElement>) {
    event.stopPropagation();
    setMenuAnchor(event.currentTarget);
  }

  function handleMenuClose() {
    setMenuAnchor(null);
  }

  function handleSelectStatus(target: ApplicationStatus) {
    handleMenuClose();
    if (target !== application.status && onMoveStatus) {
      onMoveStatus(application.id, target);
    }
  }

  return (
    <Card
      ref={isOverlay ? undefined : setNodeRef}
      style={style}
      data-testid={isOverlay ? undefined : `application-card-${application.id}`}
      elevation={0}
      sx={{
        borderRadius: 2.5,
        border: "1px solid",
        borderColor: isDragging || isOverlay ? "primary.main" : "divider",
        bgcolor: "background.paper",
        opacity: isDragging ? 0.45 : 1,
        boxShadow: isOverlay ? "0 12px 24px rgba(15, 23, 42, 0.16)" : "none",
        transition: "border-color 0.15s ease, box-shadow 0.15s ease",
        "&:hover": {
          borderColor: "primary.light",
          boxShadow: "0 4px 12px rgba(15, 23, 42, 0.06)",
        },
      }}
    >
      <CardContent sx={{ p: 2, "&:last-child": { pb: 1.5 } }}>
        <Stack spacing={1.25}>
          <Stack
            direction="row"
            justifyContent="space-between"
            alignItems="flex-start"
            spacing={0.5}
          >
            <Box sx={{ minWidth: 0, flexGrow: 1 }}>
              <Typography
                variant="subtitle2"
                fontWeight={700}
                noWrap
                title={application.company}
              >
                {application.company}
              </Typography>
              <Typography
                variant="body2"
                color="text.secondary"
                noWrap
                title={application.position}
              >
                {application.position}
              </Typography>
            </Box>

            <Stack direction="row" spacing={0.25} alignItems="center">
              {!isOverlay && onMoveStatus && (
                <Tooltip title="Durumu taşı">
                  <IconButton
                    size="small"
                    aria-label={`${application.company} durumunu değiştir`}
                    onClick={handleMenuOpen}
                  >
                    <MoreVertIcon fontSize="small" />
                  </IconButton>
                </Tooltip>
              )}
              <Box
                component="button"
                type="button"
                aria-label={`${application.company} kartını sürükle`}
                {...(isOverlay ? {} : attributes)}
                {...(isOverlay ? {} : listeners)}
                sx={{
                  border: 0,
                  bgcolor: "transparent",
                  p: 0.5,
                  borderRadius: 1,
                  display: "grid",
                  placeItems: "center",
                  color: "text.disabled",
                  cursor: isOverlay ? "grabbing" : "grab",
                  touchAction: "none",
                  "&:hover": {
                    color: "text.secondary",
                    bgcolor: "action.hover",
                  },
                }}
              >
                <DragIndicatorIcon fontSize="small" />
              </Box>
            </Stack>
          </Stack>

          <Stack direction="row" alignItems="center" spacing={0.75}>
            <CalendarTodayOutlinedIcon
              sx={{ fontSize: 13, color: "text.disabled" }}
            />
            <Typography variant="caption" color="text.secondary">
              {application.applied_at}
            </Typography>
            {application.job_url && (
              <Tooltip title="İlan linkini aç">
                <Link
                  href={application.job_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label="İlan linkini yeni sekmede aç"
                  sx={{
                    ml: "auto !important",
                    display: "inline-flex",
                    alignItems: "center",
                    color: "primary.main",
                  }}
                >
                  <OpenInNewIcon sx={{ fontSize: 14 }} />
                </Link>
              </Tooltip>
            )}
          </Stack>

          {application.notes && (
            <Typography
              variant="caption"
              color="text.secondary"
              sx={{
                display: "-webkit-box",
                WebkitLineClamp: 2,
                WebkitBoxOrient: "vertical",
                overflow: "hidden",
              }}
            >
              {application.notes}
            </Typography>
          )}

          {isTerminal && (
            <Box>
              <Chip
                label="Son durum"
                size="small"
                sx={{
                  height: 20,
                  fontSize: "0.68rem",
                  fontWeight: 700,
                  bgcolor:
                    application.status === "offer" ? "#d1fae5" : "#fee2e2",
                  color:
                    application.status === "offer" ? "#047857" : "#b91c1c",
                }}
              />
            </Box>
          )}

          <Divider />

          <Stack
            direction="row"
            justifyContent="space-between"
            alignItems="center"
          >
            <Link
              component={RouterLink}
              to={`/applications/${application.id}`}
              variant="caption"
              fontWeight={600}
              underline="hover"
            >
              Detay
            </Link>
            <Link
              component={RouterLink}
              to={`/analyses?applicationId=${application.id}`}
              variant="caption"
              fontWeight={600}
              color="secondary.main"
              underline="hover"
              sx={{ display: "inline-flex", alignItems: "center", gap: 0.4 }}
            >
              <AutoAwesomeOutlinedIcon sx={{ fontSize: 13 }} />
              İlan Analizi
            </Link>
          </Stack>
        </Stack>
      </CardContent>

      <Menu
        anchorEl={menuAnchor}
        open={Boolean(menuAnchor)}
        onClose={handleMenuClose}
      >
        {KANBAN_COLUMNS.filter((col) => col.status !== application.status).map(
          (col) => (
            <MenuItem
              key={col.status}
              onClick={() => handleSelectStatus(col.status)}
            >
              {col.label} sütununa taşı
            </MenuItem>
          ),
        )}
      </Menu>
    </Card>
  );
}
