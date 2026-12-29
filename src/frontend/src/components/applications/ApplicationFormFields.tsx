import { Stack, TextField } from "@mui/material";
import type {
  ApplicationFormErrors,
  ApplicationFormValues,
} from "../../utils/applicationForm";

interface ApplicationFormFieldsProps {
  values: ApplicationFormValues;
  errors: ApplicationFormErrors;
  onChange: (field: keyof ApplicationFormValues, value: string) => void;
  disabled: boolean;
  /** Yeni başvuruda mülakat tarihi yoktur; backend yalnızca düzenlemede kabul eder. */
  showInterview?: boolean;
}

export function ApplicationFormFields({
  values,
  errors,
  onChange,
  disabled,
  showInterview = false,
}: ApplicationFormFieldsProps) {
  function field(name: keyof ApplicationFormValues) {
    return {
      name,
      value: values[name],
      onChange: (event: { target: { value: string } }) => onChange(name, event.target.value),
      error: Boolean(errors[name]),
      helperText: errors[name],
      disabled,
      fullWidth: true,
    };
  }

  return (
    <Stack spacing={2}>
      <TextField label="Şirket" required {...field("company")} />
      <TextField label="Pozisyon" required {...field("position")} />
      <Stack direction={{ xs: "column", sm: "row" }} spacing={2}>
        <TextField
          label="Başvuru Tarihi"
          type="date"
          required
          InputLabelProps={{ shrink: true }}
          {...field("appliedAt")}
        />
        {showInterview && (
          <TextField
            label="Mülakat Tarihi (Opsiyonel)"
            type="datetime-local"
            InputLabelProps={{ shrink: true }}
            {...field("interviewAt")}
          />
        )}
      </Stack>
      <TextField
        label="İlan Linki (Opsiyonel)"
        type="url"
        placeholder="https://..."
        {...field("jobUrl")}
      />
      <TextField label="Notlar (Opsiyonel)" multiline minRows={3} {...field("notes")} />
    </Stack>
  );
}
