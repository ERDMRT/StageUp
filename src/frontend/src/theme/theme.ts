import { createTheme } from "@mui/material/styles";

export const MONO_FONT_FAMILY =
  '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace';

export const theme = createTheme({
  palette: {
    mode: "light",
    primary: {
      main: "#11181C",
      dark: "#0B1013",
      light: "#27333A",
      contrastText: "#FFFFFF",
    },
    secondary: {
      main: "#0D9488",
      dark: "#0F766E",
      light: "#14B8A6",
      contrastText: "#FFFFFF",
    },
    info: {
      main: "#2563EB",
      dark: "#1D4ED8",
      light: "#EFF6FF",
    },
    success: {
      main: "#059669",
      dark: "#065F46",
      light: "#ECFDF5",
    },
    warning: {
      main: "#D97706",
      dark: "#92400E",
      light: "#FFFBEB",
    },
    error: {
      main: "#DC2626",
      dark: "#991B1B",
      light: "#FEF2F2",
    },
    background: {
      default: "#FAF9F6",
      paper: "#FFFFFF",
    },
    text: {
      primary: "#11181C",
      secondary: "#5B6470",
      disabled: "#9AA1AC",
    },
    divider: "#E6E4DD",
  },
  typography: {
    fontFamily:
      '"Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif',
    h4: {
      fontWeight: 800,
      letterSpacing: "-0.03em",
      lineHeight: 1.15,
    },
    h5: {
      fontWeight: 800,
      letterSpacing: "-0.025em",
      lineHeight: 1.2,
    },
    h6: {
      fontWeight: 700,
      letterSpacing: "-0.02em",
      lineHeight: 1.3,
    },
    subtitle1: {
      fontWeight: 700,
      letterSpacing: "-0.015em",
    },
    subtitle2: {
      fontWeight: 700,
      letterSpacing: "-0.01em",
    },
    body2: {
      lineHeight: 1.55,
    },
    button: {
      textTransform: "none",
      fontWeight: 600,
      letterSpacing: "-0.01em",
    },
  },
  shape: {
    borderRadius: 10,
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          backgroundColor: "#FAF9F6",
          color: "#11181C",
          WebkitFontSmoothing: "antialiased",
          MozOsxFontSmoothing: "grayscale",
        },
        "@media (prefers-reduced-motion: reduce)": {
          "*, *::before, *::after": {
            animationDuration: "0.01ms !important",
            animationIterationCount: "1 !important",
            transitionDuration: "0.01ms !important",
          },
        },
      },
    },
    MuiButton: {
      defaultProps: {
        disableElevation: true,
      },
      styleOverrides: {
        root: {
          borderRadius: 8,
          transition:
            "background-color 150ms ease, border-color 150ms ease, transform 120ms ease, box-shadow 150ms ease",
          "&:active": {
            transform: "translateY(1px)",
          },
        },
        containedPrimary: {
          backgroundColor: "#11181C",
          "&:hover": {
            backgroundColor: "#1E293B",
          },
        },
        containedSecondary: {
          backgroundColor: "#0D9488",
          "&:hover": {
            backgroundColor: "#0F766E",
          },
        },
        outlined: {
          borderColor: "#DDDAD2",
          "&:hover": {
            borderColor: "#11181C",
            backgroundColor: "rgba(17, 24, 28, 0.03)",
          },
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: "none",
        },
      },
    },
    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          backgroundColor: "#FFFFFF",
          borderRadius: 8,
          transition: "border-color 150ms ease, box-shadow 150ms ease",
          "& .MuiOutlinedInput-notchedOutline": {
            borderColor: "#DDDAD2",
          },
          "&:hover .MuiOutlinedInput-notchedOutline": {
            borderColor: "#9AA1AC",
          },
          "&.Mui-focused .MuiOutlinedInput-notchedOutline": {
            borderColor: "#0D9488",
            borderWidth: "1.5px",
          },
          "&.Mui-focused": {
            boxShadow: "0 0 0 3px rgba(13, 148, 136, 0.14)",
          },
        },
      },
    },
    MuiInputLabel: {
      styleOverrides: {
        root: {
          "&.Mui-focused": {
            color: "#0F766E",
          },
        },
      },
    },
    MuiAlert: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          border: "1px solid transparent",
        },
        standardError: {
          backgroundColor: "#FEF2F2",
          borderColor: "#FECACA",
          color: "#991B1B",
        },
        standardWarning: {
          backgroundColor: "#FFFBEB",
          borderColor: "#FDE68A",
          color: "#92400E",
        },
        standardSuccess: {
          backgroundColor: "#ECFDF5",
          borderColor: "#A7F3D0",
          color: "#065F46",
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 7,
          fontWeight: 600,
        },
      },
    },
    MuiDialog: {
      styleOverrides: {
        paper: {
          borderRadius: 14,
          border: "1px solid #E6E4DD",
          boxShadow: "0 24px 48px rgba(17, 24, 28, 0.14)",
        },
      },
    },
    MuiMenu: {
      styleOverrides: {
        paper: {
          borderRadius: 10,
          border: "1px solid #E6E4DD",
          boxShadow: "0 12px 28px rgba(17, 24, 28, 0.10)",
        },
      },
    },
    MuiLink: {
      styleOverrides: {
        root: {
          color: "#0F766E",
          textUnderlineOffset: "3px",
          "&:hover": {
            color: "#115E59",
          },
        },
      },
    },
  },
});
