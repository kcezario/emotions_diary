import type { ReactNode } from 'react'

import { ThemeProvider } from '@mui/material/styles'

import { appTheme } from '../theme/appTheme'

type AppProvidersProps = {
  children: ReactNode
}

/** Minimal providers for the E0 shell. Query/i18n/router arrive with product epics. */
export function AppProviders({ children }: AppProvidersProps) {
  return <ThemeProvider theme={appTheme}>{children}</ThemeProvider>
}
