export const DISPLAY_LOCALE = 'en-US'

const EMPTY_VALUE = '—'

const numberFormatter = new Intl.NumberFormat(DISPLAY_LOCALE)
const compactFormatter = new Intl.NumberFormat(DISPLAY_LOCALE, { notation: 'compact' })
const percentFormatter = new Intl.NumberFormat(DISPLAY_LOCALE, {
  style: 'percent',
  maximumFractionDigits: 0,
})
const currencyFormatter = new Intl.NumberFormat(DISPLAY_LOCALE, {
  style: 'currency',
  currency: 'USD',
  minimumFractionDigits: 2,
  maximumFractionDigits: 4,
})
const dateTimeFormatter = new Intl.DateTimeFormat(DISPLAY_LOCALE, {
  dateStyle: 'medium',
  timeStyle: 'short',
})
const shortDateFormatter = new Intl.DateTimeFormat(DISPLAY_LOCALE, {
  month: 'short',
  day: 'numeric',
  timeZone: 'UTC',
})
const relativeFormatter = new Intl.RelativeTimeFormat(DISPLAY_LOCALE, { numeric: 'auto' })
const languageNames = new Intl.DisplayNames([DISPLAY_LOCALE], { type: 'language' })

export function formatNumber(value: number | null): string {
  return value === null ? EMPTY_VALUE : numberFormatter.format(value)
}

export function formatCompactNumber(value: number | null): string {
  return value === null ? EMPTY_VALUE : compactFormatter.format(value)
}

export function formatPercent(ratio: number | null): string {
  return ratio === null ? EMPTY_VALUE : percentFormatter.format(ratio)
}

export function formatCurrency(amountUsd: number | null): string {
  return amountUsd === null ? EMPTY_VALUE : currencyFormatter.format(amountUsd)
}

export function formatDuration(seconds: number | null): string {
  if (seconds === null) return EMPTY_VALUE
  const rounded = Math.round(seconds)
  if (rounded < 60) return `${rounded} s`
  const minutes = Math.floor(rounded / 60)
  const remainder = rounded % 60
  if (minutes < 60) return remainder === 0 ? `${minutes} min` : `${minutes} min ${remainder} s`
  const hours = Math.floor(minutes / 60)
  return `${hours} h ${minutes % 60} min`
}

export function formatDateTime(isoTimestamp: string | null): string {
  return isoTimestamp === null ? EMPTY_VALUE : dateTimeFormatter.format(new Date(isoTimestamp))
}

/** Formats an ISO calendar date (YYYY-MM-DD) such as "Dec 7". */
export function formatShortDate(isoDate: string): string {
  return shortDateFormatter.format(new Date(`${isoDate}T00:00:00Z`))
}

const relativeUnits: Array<[Intl.RelativeTimeFormatUnit, number]> = [
  ['day', 86_400],
  ['hour', 3_600],
  ['minute', 60],
  ['second', 1],
]

export function formatRelativeTime(isoTimestamp: string | null, now: Date = new Date()): string {
  if (isoTimestamp === null) return EMPTY_VALUE
  const deltaSeconds = Math.round((new Date(isoTimestamp).getTime() - now.getTime()) / 1000)
  for (const [unit, secondsPerUnit] of relativeUnits) {
    if (Math.abs(deltaSeconds) >= secondsPerUnit || unit === 'second') {
      return relativeFormatter.format(Math.round(deltaSeconds / secondsPerUnit), unit)
    }
  }
  return EMPTY_VALUE
}

export function formatLanguage(code: string): string {
  try {
    return languageNames.of(code) ?? code
  } catch {
    return code
  }
}

/** Elapsed seconds between two ISO timestamps, or until `now` when the end is unknown. */
export function elapsedSeconds(
  startIso: string | null,
  endIso: string | null,
  now: Date = new Date(),
): number | null {
  if (startIso === null) return null
  const end = endIso === null ? now : new Date(endIso)
  return Math.max(0, (end.getTime() - new Date(startIso).getTime()) / 1000)
}
