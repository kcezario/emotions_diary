import type { ReactNode } from 'react'

import { ThemeProvider } from '@mui/material/styles'

import { appTheme } from '../theme/appTheme'

type AppProvidersProps = {
  children: ReactNode
}

/** Application-wide providers. Router, data fetching and i18n are added here. */
export function AppProviders({ children }: AppProvidersProps) {
  return <ThemeProvider theme={appTheme}>{children}</ThemeProvider>
}
