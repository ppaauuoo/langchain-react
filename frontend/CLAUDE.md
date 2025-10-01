# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**MEA History Chat Frontend** - A modern React-based chat application for MEA (Metropolitan Electricity Authority) history inquiries with document processing capabilities.

## Development Commands

### Essential Commands
- `npm install --legacy-peer-deps` - Install dependencies (required due to React 19)
- `npm run dev` - Start development server on `http://localhost:5173`
- `npm run build` - Build for production (runs TypeScript compilation then Vite build)
- `npm run lint` - Run ESLint for code quality checks
- `npm run preview` - Preview production build locally

### Backend Requirements
- Node.js server must be running on `http://localhost:8000`
- Chat endpoint: `POST /chat`
- Document processing endpoint: `POST /process-document`

## Architecture

### Application Structure
- **Single Page Application (SPA)** with tabbed interface
- **Main component**: `src/App.tsx` contains all application logic
- **Two main tabs**: Chat interface and Document processing
- **State management**: React hooks (useState, useRef, useEffect)

### Key Components
- **Chat Interface**: Real-time messaging with session management
- **Document Upload**: Drag-and-drop file processing for PDF, TXT, DOC, DOCX
- **Responsive Design**: Works on desktop and mobile

### Technology Stack
- **React 19.1.1** with TypeScript
- **Vite 7.1.7** for build tooling
- **Axios 1.6.0** for HTTP requests
- **Lucide React 0.294.0** for icons
- **ESLint 9.36.0** with React-specific rules

### TypeScript Configuration
- Strict mode enabled with no unused locals/parameters
- Target: ES2022 (app), ES2023 (Node)
- Module: ESNext with bundler resolution
- React JSX: react-jsx transform

## Development Guidelines

### Code Style
- **TypeScript strict mode** enforced - always provide types
- **ESLint rules** must pass before committing
- **React hooks** must follow ESLint plugin rules
- **Functional components** with hooks preferred
- **Modern JavaScript** (ES2020) features allowed

### File Organization
- **Single component architecture** - main logic in `App.tsx`
- **CSS files** separate from components (`App.css`)
- **TypeScript interfaces** defined within component files
- **Assets** in `public/` directory

### API Integration
- **Base URL**: `http://localhost:8000` (defined in App.tsx:28)
- **Axios** for all HTTP requests
- **Error handling** required for all API calls
- **Loading states** must be managed for async operations
- **Session management** - maintain conversation context via `sessionId`

### State Management Patterns
- **Local state** using React hooks
- **Session persistence** through backend session_id
- **Message history** stored in component state
- **File uploads** handled through local state and FormData

### UI/UX Requirements
- **Responsive design** for all screen sizes
- **Loading indicators** for all async operations
- **Error messages** displayed to users
- **Smooth animations** and transitions
- **Thai and English** language support

## Testing

**No testing framework is currently configured**. The project lacks:
- Testing libraries (Jest, Vitest, etc.)
- Test files or directories
- Test scripts in package.json

## Important Notes

- **React 19** requires `--legacy-peer-deps` flag for npm install
- **Backend dependency** - application won't work without local server on port 8000
- **No environment variable management** - API URL hardcoded in component
- **Single component architecture** - all logic in App.tsx, consider refactoring for scale
- **No testing infrastructure** - add testing before production deployment