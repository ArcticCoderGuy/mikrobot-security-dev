import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Home, ArrowLeft } from 'lucide-react'
import Button from '@/components/ui/Button'

const NotFound = () => {
  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center px-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="text-center"
      >
        <div className="mb-8">
          <motion.h1
            initial={{ scale: 0.8 }}
            animate={{ scale: 1 }}
            transition={{ duration: 0.8, type: 'spring', stiffness: 100 }}
            className="text-9xl font-bold text-primary-600 mb-4"
          >
            404
          </motion.h1>
          <h2 className="text-2xl font-semibold text-slate-900 mb-2">Page Not Found</h2>
          <p className="text-slate-600 max-w-md mx-auto">
            Sorry, we couldn't find the page you're looking for. 
            The page might have been moved or doesn't exist.
          </p>
        </div>

        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Button variant="primary" asChild>
            <Link to="/" className="flex items-center">
              <Home className="w-4 h-4 mr-2" />
              Go Home
            </Link>
          </Button>
          <Button variant="secondary" onClick={() => window.history.back()}>
            <ArrowLeft className="w-4 h-4 mr-2" />
            Go Back
          </Button>
        </div>

        <div className="mt-12 p-6 bg-white rounded-xl shadow-sm border border-slate-200">
          <h3 className="font-semibold text-slate-900 mb-2">Need Help?</h3>
          <p className="text-sm text-slate-600 mb-4">
            If you believe this is an error, please check the URL or contact support.
          </p>
          <div className="flex flex-wrap gap-2 justify-center text-sm">
            <Link to="/" className="text-primary-600 hover:text-primary-700">Dashboard</Link>
            <span className="text-slate-400">•</span>
            <Link to="/trades" className="text-primary-600 hover:text-primary-700">Trades</Link>
            <span className="text-slate-400">•</span>
            <Link to="/signals" className="text-primary-600 hover:text-primary-700">Signals</Link>
            <span className="text-slate-400">•</span>
            <Link to="/settings" className="text-primary-600 hover:text-primary-700">Settings</Link>
          </div>
        </div>
      </motion.div>
    </div>
  )
}

export default NotFound