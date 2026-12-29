import { useState } from "react";
import {
  validateApplicationForm,
  type ApplicationFormErrors,
  type ApplicationFormValues,
} from "../utils/applicationForm";

/** Yarım bırakılan tarih alanının değeri boş görünür; tarayıcıya sorulmazsa sessizce silinmiş olur. */
function findIncompleteDates(form: HTMLFormElement): ApplicationFormErrors {
  const errors: ApplicationFormErrors = {};
  for (const name of ["appliedAt", "interviewAt"] as const) {
    const input = form.elements.namedItem(name);
    if (input instanceof HTMLInputElement && input.validity.badInput) {
      errors[name] =
        name === "interviewAt" ? "Tarihi ve saati eksiksiz girin." : "Tarihi eksiksiz girin.";
    }
  }
  return errors;
}

export function useApplicationForm(initialValues: () => ApplicationFormValues) {
  const [values, setValues] = useState(initialValues);
  const [errors, setErrors] = useState<ApplicationFormErrors>({});

  function setField(field: keyof ApplicationFormValues, value: string) {
    setValues((current) => ({ ...current, [field]: value }));
    setErrors((current) => ({ ...current, [field]: undefined }));
  }

  function reset(next: ApplicationFormValues) {
    setValues(next);
    setErrors({});
  }

  /** Hataları alanlara yazar; form gönderilebilirse `true` döner. */
  function validate(form: HTMLFormElement): boolean {
    const found = { ...validateApplicationForm(values), ...findIncompleteDates(form) };
    setErrors(found);
    return Object.keys(found).length === 0;
  }

  return { values, errors, setField, reset, validate };
}
