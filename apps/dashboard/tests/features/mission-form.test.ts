import { describe, expect, it } from 'vitest'

import {
  defaultMissionFormValues,
  type MissionFormValues,
  parseMissionForm,
} from '@/features/missions/lib/mission-form'

const validValues: MissionFormValues = {
  ...defaultMissionFormValues,
  name: '  Coastal erosion monitoring  ',
  objective: 'Compare satellite and drone based monitoring methods.',
  language: 'fr',
  referenceUrls: ['', 'https://coast.example.org/report'],
}

describe('parseMissionForm', () => {
  it('maps valid values to the API input, trimming text and dropping empty URLs', () => {
    expect(parseMissionForm(validValues)).toEqual({
      success: true,
      input: {
        name: 'Coastal erosion monitoring',
        objective: 'Compare satellite and drone based monitoring methods.',
        language: 'fr',
        referenceUrls: ['https://coast.example.org/report'],
        limits: { timeoutSeconds: 120, maxTurns: 6, maxOutputTokens: 2048 },
      },
    })
  })

  it('reports one message per invalid field', () => {
    const result = parseMissionForm({
      ...validValues,
      name: '   ',
      objective: 'Too short',
      referenceUrls: ['ftp://example.org/file', ''],
      timeoutSeconds: '900',
      maxTurns: '2.5',
    })

    expect(result).toEqual({
      success: false,
      errors: {
        name: 'Name is required',
        objective: 'Describe the objective in at least 10 characters',
        referenceUrls: 'Reference URLs must be valid http(s) addresses',
        timeoutSeconds: 'Timeout must be between 1 and 600',
        maxTurns: 'Maximum turns must be a whole number',
      },
    })
  })
})
