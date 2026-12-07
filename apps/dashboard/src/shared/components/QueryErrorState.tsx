import { AlertTriangle, RotateCw } from 'lucide-react'

import { Alert, AlertAction, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'

interface QueryErrorStateProps {
  error: unknown
  title?: string
  onRetry?: () => void
}

function describeError(error: unknown): string {
  if (error instanceof Error) return error.message
  return 'An unexpected error occurred.'
}

export function QueryErrorState({
  error,
  title = 'Unable to load data',
  onRetry,
}: QueryErrorStateProps) {
  return (
    <Alert variant="destructive">
      <AlertTriangle />
      <AlertTitle>{title}</AlertTitle>
      <AlertDescription>{describeError(error)}</AlertDescription>
      {onRetry && (
        <AlertAction>
          <Button variant="outline" size="sm" onClick={onRetry}>
            <RotateCw />
            Retry
          </Button>
        </AlertAction>
      )}
    </Alert>
  )
}
