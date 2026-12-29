import { Box, Typography } from "@mui/material";

interface BrandMarkProps {
  size?: number;
  inverted?: boolean;
  showWordmark?: boolean;
}

export function BrandMark({
  size = 28,
  inverted = false,
  showWordmark = true,
}: BrandMarkProps) {
  const tileBg = inverted ? "#0D9488" : "#11181C";
  const stepColor = "#FFFFFF";
  const peakColor = inverted ? "#CCFBF1" : "#14B8A6";
  const textColor = inverted ? "#FFFFFF" : "#11181C";

  return (
    <Box
      sx={{
        display: "inline-flex",
        alignItems: "center",
        gap: 1.1,
        userSelect: "none",
      }}
    >
      <Box
        component="svg"
        width={size}
        height={size}
        viewBox="0 0 32 32"
        fill="none"
        aria-hidden="true"
        sx={{ flexShrink: 0, display: "block" }}
      >
        <rect width="32" height="32" rx="8" fill={tileBg} />
        <rect x="7" y="19" width="5" height="6" rx="1.2" fill={stepColor} fillOpacity="0.65" />
        <rect x="13.5" y="14" width="5" height="11" rx="1.2" fill={stepColor} fillOpacity="0.88" />
        <rect x="20" y="7" width="5" height="18" rx="1.2" fill={peakColor} />
      </Box>
      {showWordmark && (
        <Typography
          component="span"
          sx={{
            fontWeight: 800,
            fontSize: size >= 32 ? "1.15rem" : "1rem",
            letterSpacing: "-0.03em",
            color: textColor,
            lineHeight: 1,
          }}
        >
          StageUp
        </Typography>
      )}
    </Box>
  );
}
