import { useState, useEffect } from 'react'
import './App.css'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Badge } from '@/components/ui/badge'
import { Textarea } from '@/components/ui/textarea'
import { Users, MessageSquare, UserCircle, Plus, Trash2, MapPin, Heart, LogOut, Shield, CheckCircle, Globe } from 'lucide-react'
import { IDKitWidget, ISuccessResult, VerificationLevel } from '@worldcoin/idkit'
import { useTranslation } from 'react-i18next'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const WORLD_ID_APP_ID = import.meta.env.VITE_WORLD_ID_APP_ID || 'app_staging_82e6a4cb38c5e0ac71f0ee3d337bdc89'
const WORLD_ID_ACTION = import.meta.env.VITE_WORLD_ID_ACTION || 'mothers-app-verify'

interface Child {
  name: string
  age: number
}

interface Mother {
  id: string
  name: string
  age: number
  children: Child[]
  cep: string
  street: string
  number: string
  neighborhood: string
  city: string
  state: string
  group_ids: string[]
  world_id_verified: boolean
  world_id_verification_level?: string
  world_id_nullifier_hash?: string
  world_id_verified_at?: string
}

interface ChatMessage {
  id: string
  author_id: string
  author_name: string
  content: string
  created_at: string
}

interface Group {
  id: string
  name: string
  age_range: string
  community_id: string
  member_ids: string[]
  messages: ChatMessage[]
}

interface Community {
  id: string
  name: string
  neighborhood: string
  city: string
  state: string
  member_ids: string[]
  group_ids: string[]
}

interface Comment {
  id: string
  author_id: string
  author_name: string
  content: string
  created_at: string
}

interface Topic {
  id: string
  category: string
  title: string
  content: string
  author_id: string
  author_name: string
  created_at: string
  comments: Comment[]
}

interface User {
  id: string
  email: string
  name: string
  mother_id: string | null
}

const MomIllustration = () => (
  <svg viewBox="0 0 300 260" className="w-40 h-40 mx-auto mb-4">
    {/* Sky background */}
    <rect x="0" y="0" width="300" height="180" fill="#E0F2FE" opacity="0.3" />
    
    {/* Street/Ground */}
    <rect x="0" y="180" width="300" height="80" fill="#E5E7EB" opacity="0.5" />
    <rect x="0" y="185" width="300" height="3" fill="#D1D5DB" opacity="0.7" />
    
    {/* Road markings */}
    <rect x="20" y="195" width="15" height="3" fill="#FEF3C7" opacity="0.6" />
    <rect x="50" y="195" width="15" height="3" fill="#FEF3C7" opacity="0.6" />
    <rect x="80" y="195" width="15" height="3" fill="#FEF3C7" opacity="0.6" />
    <rect x="235" y="195" width="15" height="3" fill="#FEF3C7" opacity="0.6" />
    <rect x="265" y="195" width="15" height="3" fill="#FEF3C7" opacity="0.6" />
    
    {/* Houses in background - more detailed with equal spacing */}
    {/* Left house */}
    <rect x="40" y="130" width="45" height="40" fill="#FCA5A5" opacity="0.6" />
    <path d="M 40 130 L 62.5 110 L 85 130 Z" fill="#DC2626" opacity="0.6" />
    <rect x="47" y="150" width="10" height="20" fill="#7F1D1D" opacity="0.5" />
    <rect x="70" y="140" width="10" height="12" fill="#FEF3C7" opacity="0.7" />
    <rect x="70" y="157" width="10" height="13" fill="#FEF3C7" opacity="0.7" />
    <circle cx="52" cy="160" r="2" fill="#F59E0B" opacity="0.6" />
    
    {/* Middle house */}
    <rect x="125" y="125" width="50" height="45" fill="#A78BFA" opacity="0.6" />
    <path d="M 125 125 L 150 105 L 175 125 Z" fill="#7C3AED" opacity="0.6" />
    <rect x="133" y="147" width="12" height="23" fill="#4C1D95" opacity="0.5" />
    <rect x="155" y="137" width="12" height="15" fill="#FEF3C7" opacity="0.7" />
    <rect x="155" y="157" width="12" height="13" fill="#FEF3C7" opacity="0.7" />
    <circle cx="138" cy="158" r="2" fill="#F59E0B" opacity="0.6" />
    
    {/* Right house */}
    <rect x="215" y="130" width="45" height="40" fill="#93C5FD" opacity="0.6" />
    <path d="M 215 130 L 237.5 110 L 260 130 Z" fill="#2563EB" opacity="0.6" />
    <rect x="222" y="150" width="10" height="20" fill="#1E3A8A" opacity="0.5" />
    <rect x="243" y="140" width="10" height="12" fill="#FEF3C7" opacity="0.7" />
    <rect x="243" y="157" width="10" height="13" fill="#FEF3C7" opacity="0.7" />
    <circle cx="227" cy="160" r="2" fill="#F59E0B" opacity="0.6" />
    
    {/* Small people between houses - centered in gaps */}
    {/* Person 1 - between left and middle house */}
    <circle cx="105" cy="155" r="8" fill="#FCA5A5" opacity="0.7" />
    <path d="M 97 163 Q 105 168 113 163 L 113 178 Q 105 181 97 178 Z" fill="#FEE2E2" opacity="0.7" />
    <circle cx="102" cy="154" r="1.5" fill="#7F1D1D" />
    <circle cx="108" cy="154" r="1.5" fill="#7F1D1D" />
    <path d="M 102 158 Q 105 160 108 158" stroke="#7F1D1D" strokeWidth="1" fill="none" />
    
    {/* Person 2 - between middle and right house */}
    <circle cx="195" cy="155" r="8" fill="#93C5FD" opacity="0.7" />
    <path d="M 187 163 Q 195 168 203 163 L 203 178 Q 195 181 187 178 Z" fill="#DBEAFE" opacity="0.7" />
    <circle cx="192" cy="154" r="1.5" fill="#1E3A8A" />
    <circle cx="198" cy="154" r="1.5" fill="#1E3A8A" />
    <path d="M 192 158 Q 195 160 198 158" stroke="#1E3A8A" strokeWidth="1" fill="none" />
    
    {/* Sidewalk/path */}
    <rect x="0" y="180" width="300" height="4" rx="2" fill="#9CA3AF" opacity="0.7" />
    
    {/* Fence elements - more complete */}
    <rect x="55" y="175" width="2" height="12" fill="#78716C" opacity="0.6" />
    <rect x="65" y="175" width="2" height="12" fill="#78716C" opacity="0.6" />
    <rect x="75" y="175" width="2" height="12" fill="#78716C" opacity="0.6" />
    <rect x="85" y="175" width="2" height="12" fill="#78716C" opacity="0.6" />
    <rect x="225" y="175" width="2" height="12" fill="#78716C" opacity="0.6" />
    <rect x="235" y="175" width="2" height="12" fill="#78716C" opacity="0.6" />
    <rect x="245" y="175" width="2" height="12" fill="#78716C" opacity="0.6" />
    <rect x="255" y="175" width="2" height="12" fill="#78716C" opacity="0.6" />
    <rect x="55" y="180" width="35" height="1.5" fill="#78716C" opacity="0.6" />
    <rect x="225" y="180" width="35" height="1.5" fill="#78716C" opacity="0.6" />
    
    {/* Mailbox */}
    <rect x="100" y="175" width="8" height="12" fill="#DC2626" opacity="0.7" />
    <path d="M 100 175 Q 104 172 108 175" fill="#DC2626" opacity="0.7" />
    <rect x="102" y="178" width="4" height="3" fill="#FEF3C7" opacity="0.8" />
  </svg>
)

const PlayIllustration = () => (
  <svg viewBox="0 0 240 240" className="w-32 h-32">
    <circle cx="120" cy="120" r="90" fill="#FEF3C7" opacity="0.3" />
    
    <rect x="40" y="140" width="160" height="4" rx="2" fill="#D1D5DB" opacity="0.6" />
    
    <rect x="50" y="100" width="40" height="40" rx="3" fill="#FCA5A5" />
    <circle cx="60" cy="110" r="3" fill="#7F1D1D" />
    <circle cx="80" cy="110" r="3" fill="#7F1D1D" />
    <path d="M 60 120 Q 70 125 80 120" stroke="#7F1D1D" strokeWidth="2" fill="none" />
    
    <circle cx="120" cy="80" r="25" fill="#93C5FD" />
    <circle cx="113" cy="75" r="3" fill="#1E3A8A" />
    <circle cx="127" cy="75" r="3" fill="#1E3A8A" />
    <path d="M 113 85 Q 120 88 127 85" stroke="#1E3A8A" strokeWidth="2" fill="none" />
    <path d="M 95 105 Q 120 115 145 105 L 145 135 Q 120 143 95 135 Z" fill="#DBEAFE" />
    
    <rect x="150" y="100" width="40" height="40" rx="3" fill="#A78BFA" />
    <circle cx="160" cy="110" r="3" fill="#4C1D95" />
    <circle cx="180" cy="110" r="3" fill="#4C1D95" />
    <path d="M 160 120 Q 170 125 180 120" stroke="#4C1D95" strokeWidth="2" fill="none" />
    
    <path d="M 60 60 L 80 50 L 100 60 L 90 80 L 70 80 Z" fill="#FDE68A" opacity="0.7" />
    <path d="M 140 60 L 160 50 L 180 60 L 170 80 L 150 80 Z" fill="#FDE68A" opacity="0.7" />
    
    <circle cx="120" cy="160" r="6" fill="#F59E0B" />
    <circle cx="100" cy="165" r="5" fill="#F59E0B" opacity="0.7" />
    <circle cx="140" cy="165" r="5" fill="#F59E0B" opacity="0.7" />
  </svg>
)

const WorldIDLogo = ({ text }: { text: string }) => (
  <div className="flex items-center gap-2 opacity-60">
    <img 
      src="https://mintcdn.com/tfh/vNgKkjbn9HQ46Vw7/logo/world-logo.svg?fit=max&auto=format&n=vNgKkjbn9HQ46Vw7&q=85&s=6b41ff1b547fcdde3e37c0adf5e665dc" 
      alt="World ID" 
      className="h-5 w-auto"
    />
    <span className="text-xs font-medium text-gray-600">{text}</span>
  </div>
)

function App() {
  const { t, i18n } = useTranslation()
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [isLogin, setIsLogin] = useState(true)
  const [user, setUser] = useState<User | null>(null)
  
  const [authForm, setAuthForm] = useState({
    email: '',
    password: '',
    name: ''
  })

  const [currentMother, setCurrentMother] = useState<Mother | null>(null)
  const [communities, setCommunities] = useState<Community[]>([])
  const [topics, setTopics] = useState<Topic[]>([])
  const [selectedTopic, setSelectedTopic] = useState<Topic | null>(null)
  const [selectedCommunity, setSelectedCommunity] = useState<Community | null>(null)
  const [communityMembers, setCommunityMembers] = useState<Mother[]>([])
  const [communityGroups, setCommunityGroups] = useState<Group[]>([])
  const [selectedGroup, setSelectedGroup] = useState<Group | null>(null)
  const [groupMessages, setGroupMessages] = useState<ChatMessage[]>([])
  const [newMessage, setNewMessage] = useState('')
  const [activeTab, setActiveTab] = useState('profile')
  
  const [profileForm, setProfileForm] = useState({
    name: '',
    age: '',
    cep: '',
    street: '',
    number: '',
    neighborhood: '',
    city: '',
    state: ''
  })
  
  const [children, setChildren] = useState<Child[]>([{ name: '', age: 0 }])
  
  const [topicForm, setTopicForm] = useState({
    category: 'health',
    title: '',
    content: ''
  })
  
  const [commentContent, setCommentContent] = useState('')
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)
  const [loadingCep, setLoadingCep] = useState(false)

  useEffect(() => {
    const savedToken = localStorage.getItem('token')
    if (savedToken) {
      verifyToken(savedToken)
    }
  }, [])

  useEffect(() => {
    if (isAuthenticated) {
      fetchTopics()
      fetchCommunities()
    }
  }, [isAuthenticated])

  const verifyToken = async (savedToken: string) => {
    try {
      const response = await fetch(`${API_URL}/api/auth/me?token=${savedToken}`)
      if (response.ok) {
        const userData = await response.json()
        setUser(userData)
        setIsAuthenticated(true)
      } else {
        localStorage.removeItem('token')
      }
    } catch (error) {
      console.error('Error verifying token:', error)
      localStorage.removeItem('token')
    }
  }

  const handleAuth = async () => {
    try {
      const endpoint = isLogin ? '/api/auth/login' : '/api/auth/register'
      const body = isLogin 
        ? { email: authForm.email, password: authForm.password }
        : authForm

      const response = await fetch(`${API_URL}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      })

      if (!response.ok) {
        const error = await response.json()
        alert(error.detail || t('authError'))
        return
      }

      const data = await response.json()
      setUser(data.user)
      setIsAuthenticated(true)
      localStorage.setItem('token', data.token)
      
      if (data.mother) {
        setCurrentMother(data.mother)
      }
      
      setAuthForm({ email: '', password: '', name: '' })
    } catch (error) {
      console.error('Error during authentication:', error)
      alert('Erro ao conectar com o servidor')
    }
  }

  const handleLogout = () => {
    setIsAuthenticated(false)
    setUser(null)
    setCurrentMother(null)
    localStorage.removeItem('token')
  }

  const fetchCommunities = async () => {
    try {
      const response = await fetch(`${API_URL}/api/communities`)
      const data = await response.json()
      setCommunities(data)
    } catch (error) {
      console.error('Error fetching communities:', error)
    }
  }

  const fetchCommunityGroups = async (communityId: string) => {
    try {
      const response = await fetch(`${API_URL}/api/communities/${communityId}/groups`)
      const data = await response.json()
      setCommunityGroups(data)
    } catch (error) {
      console.error('Error fetching community groups:', error)
    }
  }

  const fetchGroupMessages = async (groupId: string) => {
    try {
      const response = await fetch(`${API_URL}/api/groups/${groupId}/messages`)
      const data = await response.json()
      setGroupMessages(data)
    } catch (error) {
      console.error('Error fetching group messages:', error)
    }
  }

  const sendGroupMessage = async () => {
    if (!currentMother || !selectedGroup || !newMessage.trim()) return
    try {
      await fetch(`${API_URL}/api/groups/${selectedGroup.id}/messages`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          author_id: currentMother.id,
          content: newMessage
        })
      })
      setNewMessage('')
      fetchGroupMessages(selectedGroup.id)
    } catch (error) {
      console.error('Error sending message:', error)
    }
  }

  const fetchTopics = async () => {
    try {
      const url = selectedCategory 
        ? `${API_URL}/api/topics?category=${selectedCategory}`
        : `${API_URL}/api/topics`
      const response = await fetch(url)
      const data = await response.json()
      setTopics(data)
    } catch (error) {
      console.error('Error fetching topics:', error)
    }
  }

  useEffect(() => {
    if (isAuthenticated) {
      fetchTopics()
    }
  }, [selectedCategory, isAuthenticated])

  const handleCepChange = async (cep: string) => {
    setProfileForm({ ...profileForm, cep })
    
    const cleanCep = cep.replace(/\D/g, '')
    if (cleanCep.length === 8) {
      setLoadingCep(true)
      try {
        const response = await fetch(`https://viacep.com.br/ws/${cleanCep}/json/`)
        const data = await response.json()
        
        if (!data.erro) {
          setProfileForm(prev => ({
            ...prev,
            cep,
            street: data.logradouro || prev.street,
            neighborhood: data.bairro || prev.neighborhood,
            city: data.localidade || prev.city,
            state: data.uf || prev.state
          }))
        }
      } catch (error) {
        console.error('Error fetching CEP:', error)
      } finally {
        setLoadingCep(false)
      }
    }
  }

  const handleCreateProfile = async () => {
    try {
      const response = await fetch(`${API_URL}/api/mothers`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...profileForm,
          age: parseInt(profileForm.age),
          children: children.filter(c => c.name && c.age > 0)
        })
      })
      const data = await response.json()
      setCurrentMother(data)
      fetchCommunities()
      alert('Perfil criado com sucesso!')
    } catch (error) {
      console.error('Error creating profile:', error)
      alert('Erro ao criar perfil')
    }
  }

  const handleUpdateProfile = async () => {
    if (!currentMother) return
    try {
      const response = await fetch(`${API_URL}/api/mothers/${currentMother.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...profileForm,
          age: parseInt(profileForm.age),
          children: children.filter(c => c.name && c.age > 0)
        })
      })
      const data = await response.json()
      setCurrentMother(data)
      fetchCommunities()
      alert(t('profileUpdatedSuccess'))
    } catch (error) {
      console.error('Error updating profile:', error)
      alert(t('profileUpdateError'))
    }
  }

  const handleViewCommunity = async (community: Community) => {
    setSelectedCommunity(community)
    setSelectedGroup(null)
    try {
      const response = await fetch(`${API_URL}/api/communities/${community.id}/members`)
      const data = await response.json()
      setCommunityMembers(data)
      await fetchCommunityGroups(community.id)
    } catch (error) {
      console.error('Error fetching community members:', error)
    }
  }

  const handleViewGroup = async (group: Group) => {
    setSelectedGroup(group)
    await fetchGroupMessages(group.id)
  }

  const handleCreateTopic = async () => {
    if (!currentMother) {
      alert(t('createProfileFirst'))
      return
    }
    try {
      await fetch(`${API_URL}/api/topics`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...topicForm,
          author_id: currentMother.id
        })
      })
      setTopicForm({ category: 'health', title: '', content: '' })
      fetchTopics()
      alert(t('topicCreatedSuccess'))
    } catch (error) {
      console.error('Error creating topic:', error)
      alert(t('topicCreatedError'))
    }
  }

  const handleAddComment = async () => {
    if (!currentMother || !selectedTopic) return
    try {
      await fetch(`${API_URL}/api/topics/${selectedTopic.id}/comments`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          author_id: currentMother.id,
          content: commentContent
        })
      })
      const response = await fetch(`${API_URL}/api/topics/${selectedTopic.id}`)
      const data = await response.json()
      setSelectedTopic(data)
      setCommentContent('')
    } catch (error) {
      console.error('Error adding comment:', error)
    }
  }

  const addChild = () => {
    setChildren([...children, { name: '', age: 0 }])
  }

  const removeChild = (index: number) => {
    setChildren(children.filter((_, i) => i !== index))
  }

  const updateChild = (index: number, field: 'name' | 'age', value: string | number) => {
    const newChildren = [...children]
    newChildren[index] = { ...newChildren[index], [field]: value }
    setChildren(newChildren)
  }

  const handleWorldIDVerify = async (result: ISuccessResult) => {
    if (!currentMother) {
      alert(t('createProfileFirst'))
      return
    }
    
    try {
      const response = await fetch(`${API_URL}/api/worldid/verify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          mother_id: currentMother.id,
          nullifier_hash: result.nullifier_hash,
          proof: result.proof,
          merkle_root: result.merkle_root,
          verification_level: result.verification_level
        })
      })
      
      if (!response.ok) {
        const error = await response.json()
        alert(`${t('verificationError')}: ${error.detail}`)
        return
      }
      
      const data = await response.json()
      setCurrentMother(data)
      alert(t('verificationSuccessAlert'))
    } catch (error) {
      console.error('Error verifying World ID:', error)
      alert(t('verificationErrorAlert'))
    }
  }

  const changeLanguage = (lng: string) => {
    i18n.changeLanguage(lng)
  }

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-pink-50 via-purple-50 to-yellow-50 flex items-center justify-center p-4">
        <Card className="w-full max-w-md shadow-xl">
          <CardHeader className="text-center space-y-4">
            <div className="flex justify-end gap-2 mb-2">
              <Button
                variant={i18n.language === 'en' ? 'default' : 'ghost'}
                size="sm"
                onClick={() => changeLanguage('en')}
                className="text-xs"
              >
                EN
              </Button>
              <Button
                variant={i18n.language === 'es' ? 'default' : 'ghost'}
                size="sm"
                onClick={() => changeLanguage('es')}
                className="text-xs"
              >
                ES
              </Button>
              <Button
                variant={i18n.language === 'pt' ? 'default' : 'ghost'}
                size="sm"
                onClick={() => changeLanguage('pt')}
                className="text-xs"
              >
                PT
              </Button>
            </div>
            <MomIllustration />
            <div>
              <CardTitle className="text-3xl font-bold text-purple-600 flex items-center justify-center gap-2">
                <Heart className="w-8 h-8 fill-pink-400 text-pink-400" />
                {t('appTitle')}
              </CardTitle>
              <CardDescription className="text-base mt-2">
                {t('appSubtitle')}
              </CardDescription>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex gap-2 mb-4">
              <Button
                variant={isLogin ? 'default' : 'outline'}
                className={isLogin ? 'flex-1 bg-purple-600 hover:bg-purple-700' : 'flex-1'}
                onClick={() => setIsLogin(true)}
              >
                {t('login')}
              </Button>
              <Button
                variant={!isLogin ? 'default' : 'outline'}
                className={!isLogin ? 'flex-1 bg-purple-600 hover:bg-purple-700' : 'flex-1'}
                onClick={() => setIsLogin(false)}
              >
                {t('register')}
              </Button>
            </div>

            {!isLogin && (
              <div>
                <Label htmlFor="name">{t('fullName')}</Label>
                <Input
                  id="name"
                  value={authForm.name}
                  onChange={(e) => setAuthForm({ ...authForm, name: e.target.value })}
                  placeholder={t('yourFullName')}
                  className="mt-1"
                />
              </div>
            )}

            <div>
              <Label htmlFor="email">{t('email')}</Label>
              <Input
                id="email"
                type="email"
                value={authForm.email}
                onChange={(e) => setAuthForm({ ...authForm, email: e.target.value })}
                placeholder="seu@email.com"
                className="mt-1"
              />
            </div>

            <div>
              <Label htmlFor="password">{t('password')}</Label>
              <Input
                id="password"
                type="password"
                value={authForm.password}
                onChange={(e) => setAuthForm({ ...authForm, password: e.target.value })}
                placeholder="••••••••"
                className="mt-1"
              />
            </div>

            <Button
              onClick={handleAuth}
              className="w-full bg-purple-600 hover:bg-purple-700 text-lg py-6"
            >
              {isLogin ? t('login') : t('createAccount')}
            </Button>

            <div className="flex items-center justify-center gap-4 pt-4">
              <PlayIllustration />
              <div className="text-center">
                <p className="text-sm text-gray-600">
                  {t('joinMoms')}
                </p>
              </div>
            </div>

            <div className="flex justify-center pt-6 border-t border-gray-100 mt-6">
              <WorldIDLogo text={t('verifiedBy')} />
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-pink-50 via-purple-50 to-yellow-50">
      <header className="bg-white shadow-sm border-b border-purple-100">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Heart className="w-8 h-8 fill-pink-400 text-pink-400" />
              <div>
                <h1 className="text-3xl font-bold text-purple-600">{t('appTitle')}</h1>
                <p className="text-gray-600 text-sm">{t('appSubtitle').split(' ').slice(0, 5).join(' ')}</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <div className="flex gap-1">
                <Button
                  variant={i18n.language === 'en' ? 'default' : 'ghost'}
                  size="sm"
                  onClick={() => changeLanguage('en')}
                  className="text-xs h-7 px-2"
                >
                  <Globe className="w-3 h-3 mr-1" />
                  EN
                </Button>
                <Button
                  variant={i18n.language === 'es' ? 'default' : 'ghost'}
                  size="sm"
                  onClick={() => changeLanguage('es')}
                  className="text-xs h-7 px-2"
                >
                  ES
                </Button>
                <Button
                  variant={i18n.language === 'pt' ? 'default' : 'ghost'}
                  size="sm"
                  onClick={() => changeLanguage('pt')}
                  className="text-xs h-7 px-2"
                >
                  PT
                </Button>
              </div>
              <div className="text-right">
                <p className="text-sm font-medium text-gray-700">{user?.name}</p>
                <p className="text-xs text-gray-500">{user?.email}</p>
              </div>
              <Button
                variant="outline"
                size="sm"
                onClick={handleLogout}
                className="flex items-center gap-2"
              >
                <LogOut className="w-4 h-4" />
                {t('logout')}
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {currentMother && (
          <div className="mb-6 bg-white rounded-lg shadow-sm border border-purple-100 p-4">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-gradient-to-br from-purple-400 to-pink-400 rounded-full flex items-center justify-center">
                <UserCircle className="w-8 h-8 text-white" />
              </div>
              <div>
                <h2 className="text-xl font-semibold text-gray-800">{currentMother.name}</h2>
                <p className="text-sm text-gray-600 flex items-center gap-1">
                  <MapPin className="w-3 h-3" />
                  {currentMother.neighborhood}, {currentMother.city} - {currentMother.state}
                </p>
              </div>
            </div>
          </div>
        )}

        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="grid w-full grid-cols-3 mb-6 bg-white border border-purple-100">
            <TabsTrigger value="profile" className="data-[state=active]:bg-purple-100">
              <UserCircle className="w-4 h-4 mr-2" />
              {t('profile')}
            </TabsTrigger>
            <TabsTrigger value="communities" className="data-[state=active]:bg-purple-100">
              <MapPin className="w-4 h-4 mr-2" />
              {t('communities')}
            </TabsTrigger>
            <TabsTrigger value="topics" className="data-[state=active]:bg-purple-100">
              <MessageSquare className="w-4 h-4 mr-2" />
              {t('discussions')}
            </TabsTrigger>
          </TabsList>

          <TabsContent value="profile">
            <Card className="border-purple-100 shadow-sm">
              <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50">
                <CardTitle className="text-purple-700">{t('myProfile')}</CardTitle>
                <CardDescription>
                  {currentMother ? t('updateInfo') : t('createProfilePrompt')}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4 pt-6">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="name">{t('name')}</Label>
                    <Input
                      id="name"
                      value={profileForm.name}
                      onChange={(e) => setProfileForm({ ...profileForm, name: e.target.value })}
                      placeholder={t('yourFullName')}
                    />
                  </div>
                  <div>
                    <Label htmlFor="age">{t('age')}</Label>
                    <Input
                      id="age"
                      type="number"
                      value={profileForm.age}
                      onChange={(e) => setProfileForm({ ...profileForm, age: e.target.value })}
                      placeholder={t('yourAge')}
                    />
                  </div>
                </div>

                <div className="bg-yellow-50 p-4 rounded-lg border border-yellow-200">
                  <Label className="mb-2 block text-yellow-800 font-semibold">{t('children')}</Label>
                  {children.map((child, index) => (
                    <div key={index} className="flex gap-2 mb-2">
                      <Input
                        placeholder={t('childName')}
                        value={child.name}
                        onChange={(e) => updateChild(index, 'name', e.target.value)}
                        className="bg-white"
                      />
                      <Input
                        type="number"
                        placeholder={t('childAge')}
                        className="w-24 bg-white"
                        value={child.age || ''}
                        onChange={(e) => updateChild(index, 'age', parseInt(e.target.value) || 0)}
                      />
                      {children.length > 1 && (
                        <Button
                          variant="outline"
                          size="icon"
                          onClick={() => removeChild(index)}
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      )}
                    </div>
                  ))}
                  <Button variant="outline" size="sm" onClick={addChild} className="mt-2">
                    <Plus className="w-4 h-4 mr-2" />
                    {t('addChild')}
                  </Button>
                </div>

                <div>
                  <Label htmlFor="cep">{t('zipCode')}</Label>
                  <Input
                    id="cep"
                    value={profileForm.cep}
                    onChange={(e) => handleCepChange(e.target.value)}
                    placeholder="00000-000"
                    maxLength={9}
                    disabled={loadingCep}
                  />
                  {loadingCep && <p className="text-sm text-purple-600 mt-1">{t('fetchingAddress')}</p>}
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="street">{t('street')}</Label>
                    <Input
                      id="street"
                      value={profileForm.street}
                      onChange={(e) => setProfileForm({ ...profileForm, street: e.target.value })}
                      placeholder={t('streetName')}
                    />
                  </div>
                  <div>
                    <Label htmlFor="number">{t('number')}</Label>
                    <Input
                      id="number"
                      value={profileForm.number}
                      onChange={(e) => setProfileForm({ ...profileForm, number: e.target.value })}
                      placeholder={t('number')}
                    />
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-4">
                  <div>
                    <Label htmlFor="neighborhood">{t('neighborhood')}</Label>
                    <Input
                      id="neighborhood"
                      value={profileForm.neighborhood}
                      onChange={(e) => setProfileForm({ ...profileForm, neighborhood: e.target.value })}
                      placeholder={t('neighborhood')}
                    />
                  </div>
                  <div>
                    <Label htmlFor="city">{t('city')}</Label>
                    <Input
                      id="city"
                      value={profileForm.city}
                      onChange={(e) => setProfileForm({ ...profileForm, city: e.target.value })}
                      placeholder={t('city')}
                    />
                  </div>
                  <div>
                    <Label htmlFor="state">{t('state')}</Label>
                    <Input
                      id="state"
                      value={profileForm.state}
                      onChange={(e) => setProfileForm({ ...profileForm, state: e.target.value })}
                      placeholder="UF"
                      maxLength={2}
                    />
                  </div>
                </div>

                <Button
                  onClick={currentMother ? handleUpdateProfile : handleCreateProfile}
                  className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white py-6 text-lg"
                >
                  {currentMother ? t('updateProfile') : t('createProfile')}
                </Button>

                {currentMother && (
                  <div className="mt-6 pt-6 border-t border-purple-100">
                    <div className="bg-gradient-to-r from-blue-50 to-purple-50 p-6 rounded-lg border border-blue-200">
                      <div className="flex items-start gap-4">
                        <div className="w-12 h-12 bg-blue-500 rounded-full flex items-center justify-center flex-shrink-0">
                          <Shield className="w-6 h-6 text-white" />
                        </div>
                        <div className="flex-1">
                          <h3 className="text-lg font-semibold text-gray-800 mb-2">{t('worldIdVerification')}</h3>
                          {currentMother.world_id_verified ? (
                            <div className="space-y-3">
                              <div className="flex items-center gap-2 text-green-700">
                                <CheckCircle className="w-5 h-5" />
                                <span className="font-medium">{t('verifiedByWorldId')}</span>
                              </div>
                              <Badge className="bg-green-100 text-green-800 border-green-300">
                                {t('level')}: {currentMother.world_id_verification_level}
                              </Badge>
                              <p className="text-sm text-gray-600">
                                {t('verificationSuccess')}
                              </p>
                            </div>
                          ) : (
                            <div className="space-y-3">
                              <p className="text-sm text-gray-700">
                                {t('verificationRequired')}
                              </p>
                              <IDKitWidget
                                app_id={WORLD_ID_APP_ID}
                                action={WORLD_ID_ACTION}
                                verification_level={VerificationLevel.Device}
                                onSuccess={handleWorldIDVerify}
                                onError={(error) => {
                                  console.error('World ID error:', error)
                                  alert(t('verificationError'))
                                }}
                              >
                                {({ open }) => (
                                  <Button
                                    onClick={open}
                                    className="bg-blue-600 hover:bg-blue-700 text-white"
                                  >
                                    <Shield className="w-4 h-4 mr-2" />
                                    {t('verifyWithWorldId')}
                                  </Button>
                                )}
                              </IDKitWidget>
                            </div>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="communities">
            {!currentMother?.world_id_verified ? (
              <Card className="border-blue-200 shadow-sm">
                <CardHeader className="bg-gradient-to-r from-blue-50 to-purple-50">
                  <CardTitle className="text-blue-700 flex items-center gap-2">
                    <Shield className="w-6 h-6" />
                    {t('verificationNeeded')}
                  </CardTitle>
                  <CardDescription>
                    {t('verificationRequiredShort')}
                  </CardDescription>
                </CardHeader>
                <CardContent className="pt-6">
                  <div className="text-center py-8 space-y-4">
                    <div className="w-20 h-20 bg-blue-100 rounded-full flex items-center justify-center mx-auto">
                      <Shield className="w-10 h-10 text-blue-600" />
                    </div>
                    <h3 className="text-xl font-semibold text-gray-800">{t('worldIdMandatory')}</h3>
                    <p className="text-gray-600 max-w-md mx-auto">
                      {t('accessRequiresVerification')} 
                      {t('safeEnvironment')}
                    </p>
                    <Button
                      onClick={() => setActiveTab('profile')}
                      className="bg-blue-600 hover:bg-blue-700 text-white mt-4"
                    >
                      {t('goToProfileVerify')}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ) : !selectedCommunity ? (
              <Card className="border-purple-100 shadow-sm">
                <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50">
                  <CardTitle className="text-purple-700 flex items-center gap-2">
                    <MapPin className="w-6 h-6" />
                    {t('communities')}
                  </CardTitle>
                  <CardDescription>
                    {t('connectWithMoms')}
                  </CardDescription>
                </CardHeader>
                <CardContent className="pt-6">
                  <div className="grid gap-3">
                    {communities.map((community) => (
                      <div
                        key={community.id}
                        className="flex items-center justify-between p-4 border border-purple-100 rounded-lg hover:bg-purple-50 cursor-pointer transition-colors"
                        onClick={() => handleViewCommunity(community)}
                      >
                        <div>
                          <h3 className="font-semibold flex items-center gap-2 text-gray-800">
                            <MapPin className="w-4 h-4 text-purple-500" />
                            {community.name}
                          </h3>
                          <p className="text-sm text-gray-600">
                            {community.member_ids.length} {t('mothers')} • {community.group_ids.length} grupos
                          </p>
                        </div>
                        <Button variant="outline" size="sm" className="border-purple-300 text-purple-600 hover:bg-purple-50">
                          {t('viewCommunity')}
                        </Button>
                      </div>
                    ))}
                    {communities.length === 0 && (
                      <div className="text-center py-12">
                        <PlayIllustration />
                        <p className="text-gray-500 mt-4">
                          {t('noCommunities')}
                        </p>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            ) : !selectedGroup ? (
              <Card className="border-purple-100 shadow-sm">
                <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      setSelectedCommunity(null)
                      setCommunityGroups([])
                    }}
                    className="mb-4 w-fit"
                  >
                    {t('back')}
                  </Button>
                  <CardTitle className="flex items-center gap-2 text-purple-700">
                    <MapPin className="w-5 h-5" />
                    {selectedCommunity.name}
                  </CardTitle>
                  <CardDescription>
                    {selectedCommunity.member_ids.length} {t('mothers')} • {communityGroups.length} {t('ageGroups')}
                  </CardDescription>
                </CardHeader>
                <CardContent className="pt-6 space-y-6">
                  <div>
                    <h3 className="font-semibold text-gray-800 mb-3 flex items-center gap-2">
                      <Users className="w-5 h-5 text-purple-600" />
                      {t('groups')}
                    </h3>
                    <div className="grid gap-3">
                      {communityGroups.map((group) => (
                        <div
                          key={group.id}
                          className="flex items-center justify-between p-4 border border-purple-100 rounded-lg hover:bg-purple-50 cursor-pointer transition-colors"
                          onClick={() => handleViewGroup(group)}
                        >
                          <div>
                            <h4 className="font-semibold text-gray-800">{group.name}</h4>
                            <p className="text-sm text-gray-600">
                              {group.member_ids.length} {t('members')} • {group.messages.length} mensagens
                            </p>
                          </div>
                          <Button variant="outline" size="sm" className="border-purple-300 text-purple-600 hover:bg-purple-50">
                            <MessageSquare className="w-4 h-4 mr-2" />
                            Chat
                          </Button>
                        </div>
                      ))}
                    </div>
                  </div>
                  
                  <div>
                    <h3 className="font-semibold text-gray-800 mb-3">Membros da Comunidade</h3>
                    <div className="space-y-3">
                      {communityMembers.map((mother) => (
                        <div key={mother.id} className="p-4 border border-purple-100 rounded-lg bg-white hover:shadow-md transition-shadow">
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <h4 className="font-semibold text-gray-800">{mother.name}</h4>
                              <p className="text-sm text-gray-600">
                                {mother.age}{t('years')} • {mother.children.length} {t('children')}
                              </p>
                              <div className="mt-2 flex flex-wrap gap-2">
                                {mother.children.map((child, idx) => (
                                  <Badge key={idx} className="bg-yellow-100 text-yellow-800 border-yellow-300">
                                    {child.name}, {child.age}{t('years')}
                                  </Badge>
                                ))}
                              </div>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ) : (
              <Card className="border-purple-100 shadow-sm">
                <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      setSelectedGroup(null)
                      setGroupMessages([])
                    }}
                    className="mb-4 w-fit"
                  >
                    {t('back')} aos Grupos
                  </Button>
                  <CardTitle className="flex items-center gap-2 text-purple-700">
                    <Users className="w-5 h-5" />
                    {selectedGroup.name}
                  </CardTitle>
                  <CardDescription>
                    {selectedGroup.member_ids.length} {t('members')} • Chat
                  </CardDescription>
                </CardHeader>
                <CardContent className="pt-6">
                  <div className="space-y-4">
                    <div className="h-96 overflow-y-auto border border-purple-100 rounded-lg p-4 bg-gradient-to-b from-white to-purple-50">
                      {groupMessages.length === 0 ? (
                        <div className="flex flex-col items-center justify-center h-full text-center">
                          <MessageSquare className="w-12 h-12 text-purple-300 mb-2" />
                          <p className="text-gray-500">Nenhuma mensagem ainda. Seja a primeira a enviar!</p>
                        </div>
                      ) : (
                        <div className="space-y-3">
                          {groupMessages.map((message) => (
                            <div
                              key={message.id}
                              className={`p-3 rounded-lg ${
                                message.author_id === currentMother?.id
                                  ? 'bg-purple-100 ml-8'
                                  : 'bg-white border border-purple-100 mr-8'
                              }`}
                            >
                              <div className="flex items-center gap-2 mb-1">
                                <span className="font-semibold text-sm text-purple-700">
                                  {message.author_name}
                                </span>
                                <span className="text-xs text-gray-500">
                                  {new Date(message.created_at).toLocaleTimeString('pt-BR', {
                                    hour: '2-digit',
                                    minute: '2-digit'
                                  })}
                                </span>
                              </div>
                              <p className="text-gray-800">{message.content}</p>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                    
                    <div className="flex gap-2">
                      <Input
                        placeholder="Digite sua mensagem..."
                        value={newMessage}
                        onChange={(e) => setNewMessage(e.target.value)}
                        onKeyPress={(e) => {
                          if (e.key === 'Enter' && !e.shiftKey) {
                            e.preventDefault()
                            sendGroupMessage()
                          }
                        }}
                        className="flex-1"
                      />
                      <Button
                        onClick={sendGroupMessage}
                        disabled={!newMessage.trim()}
                        className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                      >
                        <MessageSquare className="w-4 h-4 mr-2" />
                        {t('send')}
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          <TabsContent value="topics">
            {!selectedTopic ? (
              <div className="space-y-4">
                <Card className="border-purple-100 shadow-sm">
                  <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50">
                    <CardTitle className="text-purple-700">{t('createTopic')}</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4 pt-6">
                    <div>
                      <Label htmlFor="category">Categoria</Label>
                      <select
                        id="category"
                        className="w-full p-2 border border-purple-200 rounded-md bg-white"
                        value={topicForm.category}
                        onChange={(e) => setTopicForm({ ...topicForm, category: e.target.value })}
                      >
                        <option value="health">{t('health')}</option>
                        <option value="behavior">{t('behavior')}</option>
                        <option value="tips">{t('tips')}</option>
                      </select>
                    </div>
                    <div>
                      <Label htmlFor="title">{t('title')}</Label>
                      <Input
                        id="title"
                        value={topicForm.title}
                        onChange={(e) => setTopicForm({ ...topicForm, title: e.target.value })}
                        placeholder={t('topicTitle')}
                      />
                    </div>
                    <div>
                      <Label htmlFor="content">{t('content')}</Label>
                      <Textarea
                        id="content"
                        value={topicForm.content}
                        onChange={(e) => setTopicForm({ ...topicForm, content: e.target.value })}
                        placeholder={t('describeYourTopic')}
                        rows={4}
                      />
                    </div>
                    <Button
                      onClick={handleCreateTopic}
                      className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                    >
                      {t('createTopic')}
                    </Button>
                  </CardContent>
                </Card>

                <Card className="border-purple-100 shadow-sm">
                  <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50">
                    <CardTitle className="text-purple-700">{t('discussionTopics')}</CardTitle>
                    <div className="flex gap-2 mt-2">
                      <Button
                        variant={selectedCategory === null ? 'default' : 'outline'}
                        size="sm"
                        onClick={() => setSelectedCategory(null)}
                        className={selectedCategory === null ? 'bg-purple-600' : ''}
                      >
                        {t('all')}
                      </Button>
                      <Button
                        variant={selectedCategory === 'health' ? 'default' : 'outline'}
                        size="sm"
                        onClick={() => setSelectedCategory('health')}
                        className={selectedCategory === 'health' ? 'bg-purple-600' : ''}
                      >
                        {t('health')}
                      </Button>
                      <Button
                        variant={selectedCategory === 'behavior' ? 'default' : 'outline'}
                        size="sm"
                        onClick={() => setSelectedCategory('behavior')}
                        className={selectedCategory === 'behavior' ? 'bg-purple-600' : ''}
                      >
                        {t('behavior')}
                      </Button>
                      <Button
                        variant={selectedCategory === 'tips' ? 'default' : 'outline'}
                        size="sm"
                        onClick={() => setSelectedCategory('tips')}
                        className={selectedCategory === 'tips' ? 'bg-purple-600' : ''}
                      >
                        {t('tips')}
                      </Button>
                    </div>
                  </CardHeader>
                  <CardContent className="pt-6">
                    <div className="space-y-3">
                      {topics.map((topic) => (
                        <div
                          key={topic.id}
                          className="p-4 border border-purple-100 rounded-lg hover:bg-purple-50 cursor-pointer transition-colors"
                          onClick={() => setSelectedTopic(topic)}
                        >
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <div className="flex items-center gap-2 mb-1">
                                <Badge className="bg-purple-100 text-purple-800 border-purple-300">{topic.category}</Badge>
                                <h3 className="font-semibold text-gray-800">{topic.title}</h3>
                              </div>
                              <p className="text-sm text-gray-600 mb-2">{topic.content}</p>
                              <p className="text-xs text-gray-500">
                                {t('by')} {topic.author_name} • {topic.comments.length} {t('comments')}
                              </p>
                            </div>
                          </div>
                        </div>
                      ))}
                      {topics.length === 0 && (
                        <div className="text-center py-12">
                          <PlayIllustration />
                          <p className="text-gray-500 mt-4">
                            {t('noTopics')}
                          </p>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              </div>
            ) : (
              <Card className="border-purple-100 shadow-sm">
                <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setSelectedTopic(null)}
                    className="mb-4 w-fit"
                  >
                    {t('back')}
                  </Button>
                  <div className="flex items-center gap-2 mb-2">
                    <Badge className="bg-purple-100 text-purple-800 border-purple-300">{selectedTopic.category}</Badge>
                  </div>
                  <CardTitle className="text-purple-700">{selectedTopic.title}</CardTitle>
                  <CardDescription>
                    {t('by')} {selectedTopic.author_name}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4 pt-6">
                  <p className="text-gray-700">{selectedTopic.content}</p>

                  <div className="border-t border-purple-100 pt-4">
                    <h3 className="font-semibold mb-3 text-gray-800">{t('comments')}</h3>
                    <div className="space-y-3 mb-4">
                      {selectedTopic.comments.map((comment) => (
                        <div key={comment.id} className="bg-purple-50 p-3 rounded-lg border border-purple-100">
                          <p className="text-sm font-semibold text-purple-700">
                            {comment.author_name}
                          </p>
                          <p className="text-sm mt-1 text-gray-700">{comment.content}</p>
                        </div>
                      ))}
                      {selectedTopic.comments.length === 0 && (
                        <p className="text-sm text-gray-500">{t('noComments')}</p>
                      )}
                    </div>

                    {currentMother && (
                      <div className="space-y-2">
                        <Textarea
                          value={commentContent}
                          onChange={(e) => setCommentContent(e.target.value)}
                          placeholder={t('addCommentPlaceholder')}
                          rows={3}
                          className="border-purple-200"
                        />
                        <Button
                          onClick={handleAddComment}
                          className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                        >
                          Comentar
                        </Button>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </main>
    </div>
  )
}

export default App
