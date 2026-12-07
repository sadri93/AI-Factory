import { z } from 'zod'

import type { CreateMissionInput } from '@/api'

export interface MissionFormValues {
  name: string
  objective: string
  language: string
  referenceUrls: [string, string]
  timeoutSeconds: string
  maxTurns: string
  maxOutputTokens: string
}

export type MissionFormField = keyof MissionFormValues
export type MissionFormErrors = Partial<Record<MissionFormField, string>>

export type MissionFormResult =
  { success: true; input: CreateMissionInput } | { success: false; errors: MissionFormErrors }

export const missionLanguages = [
  { code: 'en', label: 'English' },
  { code: 'fr', label: 'French' },
  { code: 'es', label: 'Spanish' },
  { code: 'de', label: 'German' },
  { code: 'it', label: 'Italian' },
  { code: 'pt', label: 'Portuguese' },
  { code: 'ar', label: 'Arabic' },
] as const

export const defaultMissionFormValues: MissionFormValues = {
  name: '',
  objective: '',
  language: 'en',
  referenceUrls: ['', ''],
  timeoutSeconds: '120',
  maxTurns: '6',
  maxOutputTokens: '2048',
}

const integerInRange = (label: string, min: number, max: number) =>
  z
    .string()
    .trim()
    .regex(/^\d+$/, `${label} must be a whole number`)
    .transform(Number)
    .pipe(
      z
        .number()
        .min(min, `${label} must be between ${min} and ${max}`)
        .max(max, `${label} must be between ${min} and ${max}`),
    )

const missionFormSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, 'Name is required')
    .max(120, 'Name must be at most 120 characters'),
  objective: z
    .string()
    .trim()
    .min(10, 'Describe the objective in at least 10 characters')
    .max(10_000, 'Objective must be at most 10,000 characters'),
  language: z.string().trim().min(1, 'Language is required').max(40),
  referenceUrls: z
    .array(z.string().trim())
    .transform((urls) => urls.filter((url) => url.length > 0))
    .pipe(
      z
        .array(
          z.url({
            protocol: /^https?$/,
            error: 'Reference URLs must be valid http(s) addresses',
          }),
        )
        .max(2, 'At most two reference URLs are allowed'),
    ),
  timeoutSeconds: integerInRange('Timeout', 1, 600),
  maxTurns: integerInRange('Maximum turns', 1, 12),
  maxOutputTokens: integerInRange('Maximum output tokens', 256, 4096),
})

/** Validates raw form values and maps them to the API input. */
export function parseMissionForm(values: MissionFormValues): MissionFormResult {
  const parsed = missionFormSchema.safeParse(values)
  if (!parsed.success) {
    const errors: MissionFormErrors = {}
    for (const issue of parsed.error.issues) {
      const field = issue.path[0] as MissionFormField | undefined
      if (field && !errors[field]) errors[field] = issue.message
    }
    return { success: false, errors }
  }

  const { timeoutSeconds, maxTurns, maxOutputTokens, ...brief } = parsed.data
  return {
    success: true,
    input: { ...brief, limits: { timeoutSeconds, maxTurns, maxOutputTokens } },
  }
}
