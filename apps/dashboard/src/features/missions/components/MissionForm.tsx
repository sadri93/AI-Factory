import { Loader2, Rocket } from 'lucide-react'
import { type FormEvent, type ReactNode, useId, useState } from 'react'

import type { CreateMissionInput } from '@/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'

import {
  defaultMissionFormValues,
  type MissionFormErrors,
  type MissionFormValues,
  missionLanguages,
  parseMissionForm,
} from '../lib/mission-form'

interface MissionFormProps {
  onSubmit: (input: CreateMissionInput) => void
  isSubmitting: boolean
}

export function MissionForm({ onSubmit, isSubmitting }: MissionFormProps) {
  const [values, setValues] = useState<MissionFormValues>(defaultMissionFormValues)
  const [errors, setErrors] = useState<MissionFormErrors>({})

  const update = <K extends keyof MissionFormValues>(key: K, value: MissionFormValues[K]): void =>
    setValues((current) => ({ ...current, [key]: value }))

  const updateReferenceUrl = (index: 0 | 1, value: string): void =>
    setValues((current) => {
      const referenceUrls: [string, string] = [...current.referenceUrls]
      referenceUrls[index] = value
      return { ...current, referenceUrls }
    })

  const handleSubmit = (event: FormEvent<HTMLFormElement>): void => {
    event.preventDefault()
    const result = parseMissionForm(values)
    if (!result.success) {
      setErrors(result.errors)
      return
    }
    setErrors({})
    onSubmit(result.input)
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="grid gap-6 lg:grid-cols-3">
      <Card className="lg:col-span-2">
        <CardHeader>
          <CardTitle>Mission brief</CardTitle>
          <CardDescription>
            Describe what the agents should research. Any subject and language are supported.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-5">
          <Field label="Name" error={errors.name}>
            {(props) => (
              <Input
                {...props}
                placeholder="e.g. Competitive landscape of open-source observability tools"
                value={values.name}
                maxLength={120}
                onChange={(event) => update('name', event.target.value)}
              />
            )}
          </Field>
          <Field
            label="Objective"
            hint="The research question and the expected deliverable."
            error={errors.objective}
          >
            {(props) => (
              <Textarea
                {...props}
                rows={6}
                placeholder="What should the agents find out, and what should the report contain?"
                value={values.objective}
                onChange={(event) => update('objective', event.target.value)}
              />
            )}
          </Field>
          <Field
            label="Reference URLs"
            hint="Optional. Up to two documents the agents should consider first."
            error={errors.referenceUrls}
          >
            {(props) => (
              <div className="grid gap-2 sm:grid-cols-2">
                <Input
                  {...props}
                  type="url"
                  inputMode="url"
                  placeholder="https://"
                  value={values.referenceUrls[0]}
                  onChange={(event) => updateReferenceUrl(0, event.target.value)}
                />
                <Input
                  type="url"
                  inputMode="url"
                  aria-label="Second reference URL"
                  aria-invalid={props['aria-invalid']}
                  placeholder="https://"
                  value={values.referenceUrls[1]}
                  onChange={(event) => updateReferenceUrl(1, event.target.value)}
                />
              </div>
            )}
          </Field>
        </CardContent>
      </Card>

      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Output</CardTitle>
            <CardDescription>Sources keep their original language.</CardDescription>
          </CardHeader>
          <CardContent>
            <Field label="Report language" error={errors.language}>
              {(props) => (
                <Select
                  value={values.language}
                  onValueChange={(value) => update('language', value)}
                >
                  <SelectTrigger {...props} className="w-full">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {missionLanguages.map((language) => (
                      <SelectItem key={language.code} value={language.code}>
                        {language.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              )}
            </Field>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Execution limits</CardTitle>
            <CardDescription>Bounds that keep each run predictable.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <Field label="Timeout (seconds)" error={errors.timeoutSeconds}>
              {(props) => (
                <Input
                  {...props}
                  type="number"
                  min={1}
                  max={600}
                  value={values.timeoutSeconds}
                  onChange={(event) => update('timeoutSeconds', event.target.value)}
                />
              )}
            </Field>
            <Field label="Maximum turns" error={errors.maxTurns}>
              {(props) => (
                <Input
                  {...props}
                  type="number"
                  min={1}
                  max={12}
                  value={values.maxTurns}
                  onChange={(event) => update('maxTurns', event.target.value)}
                />
              )}
            </Field>
            <Field label="Maximum output tokens" error={errors.maxOutputTokens}>
              {(props) => (
                <Input
                  {...props}
                  type="number"
                  min={256}
                  max={4096}
                  step={256}
                  value={values.maxOutputTokens}
                  onChange={(event) => update('maxOutputTokens', event.target.value)}
                />
              )}
            </Field>
          </CardContent>
        </Card>

        <Button type="submit" size="lg" className="w-full" disabled={isSubmitting}>
          {isSubmitting ? <Loader2 className="animate-spin" /> : <Rocket />}
          {isSubmitting ? 'Launching…' : 'Launch mission'}
        </Button>
      </div>
    </form>
  )
}

interface FieldControlProps {
  id: string
  'aria-invalid': boolean
  'aria-describedby'?: string
}

interface FieldProps {
  label: string
  hint?: string
  error?: string
  children: (props: FieldControlProps) => ReactNode
}

function Field({ label, hint, error, children }: FieldProps) {
  const id = useId()
  const descriptionId = `${id}-description`
  const describedBy = error || hint ? descriptionId : undefined
  return (
    <div className="space-y-2">
      <Label htmlFor={id}>{label}</Label>
      {children({ id, 'aria-invalid': Boolean(error), 'aria-describedby': describedBy })}
      {(error ?? hint) && (
        <p
          id={descriptionId}
          className={error ? 'text-sm text-destructive' : 'text-sm text-muted-foreground'}
        >
          {error ?? hint}
        </p>
      )}
    </div>
  )
}
