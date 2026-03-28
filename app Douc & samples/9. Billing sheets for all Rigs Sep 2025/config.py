"""
Configuration for Billing PDF Analysis System
"""

# Default FX Rate (OMR to USD)
DEFAULT_FX_RATE = 2.6008;

# NPT Classification Keywords
NPT_KEYWORDS = {
  'abraj_npt': [
    'repair rate',
    'breakdown rate',
    'reduce repair rate',
    'zero rate'
  ],
  'contractual_npt': [
    'rig move',
    'reduced rate',
    'force majeure',
    'special',
    'other'
  ],
  'operation': [
    'operation',
    'drilling',
    'rotating',
    'tripping'
  ]
};

# Rate Type Classifications
RATE_TYPES = {
  'abraj_npt': ['Repair Rate', 'Breakdown Rate', 'Reduce Repair Rate', 'Zero Rate'],
  'contractual_npt': ['Rig Move', 'Reduced Rate', 'Force Majeure', 'Special Rate', 'Other'],
  'operation': ['Operation', 'Drilling', 'Rotating', 'Tripping', 'Operating']
};

# Date Field Names (for extraction)
DATE_FIELDS = {
  'start': ['start date', 'commenced', 'mobilization', 'mob date'],
  'spud': ['spud', 'spud date', 'drilling commenced'],
  'release': ['release', 'release date', 'demobilization', 'demob', 'completion'],
  'td': ['td', 'total depth', 'well td', 'final depth']
};

# QC Thresholds
QC_THRESHOLDS = {
  'max_npt_percentage': 50.0,
  'max_hours_per_day': 24.0,
  'min_hours_per_day': 0.0,
  'fx_rate_deviation_percentage': 10.0
};

# Date Formats
DATE_FORMAT_ISO = '%Y-%m-%d';
DATE_FORMAT_DISPLAY = '%d-%b-%Y';

# Month Names
MONTH_NAMES = [
  'january', 'february', 'march', 'april', 'may', 'june',
  'july', 'august', 'september', 'october', 'november', 'december'
];
MONTH_ABBREV = [
  'jan', 'feb', 'mar', 'apr', 'may', 'jun',
  'jul', 'aug', 'sep', 'oct', 'nov', 'dec'
];

# Currency Symbols
CURRENCIES = {
  'OMR': 'OMR',
  'USD': 'USD',
  'RO': 'OMR',
  '$': 'USD'
};

