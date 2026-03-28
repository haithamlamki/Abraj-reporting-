"""
Quality Control Validator for Billing Data
Validates extracted data and generates QC flags.
"""

import config;
from datetime import datetime;

class QCValidator:
  """Validates billing data and generates quality control flags.""";

  def __init__(self):
    """Initialize QC validator."""
    self.hardErrors = [];
    self.warnings = [];

  def validate(self, parsedData):
    """
    Validate parsed billing data.

    @param {dict} parsedData - Parsed billing data
    @returns {dict} QC results with errors and warnings
    """
    self.hardErrors = [];
    self.warnings = [];

    self._validateTicketInfo(parsedData.get('ticket_info', {}));
    self._validateDates(parsedData.get('dates', {}));
    self._validateRates(parsedData.get('rates', []));
    self._validateNPT(parsedData.get('npt_summary', {}));
    self._validateTotals(parsedData.get('rates', []), parsedData.get('npt_summary', {}));

    return {
      'has_hard_errors': len(self.hardErrors) > 0,
      'has_warnings': len(self.warnings) > 0,
      'hard_errors': self.hardErrors,
      'warnings': self.warnings,
      'total_issues': len(self.hardErrors) + len(self.warnings)
    };

  def _validateTicketInfo(self, ticketInfo):
    """Validate ticket information fields."""
    # Hard Errors: Missing critical fields
    if not ticketInfo.get('ticket_number'):
      self.hardErrors.append({
        'field': 'ticket_number',
        'severity': 'hard_error',
        'message': 'Missing Ticket Number - required for posting'
      });

    if not ticketInfo.get('rig'):
      self.hardErrors.append({
        'field': 'rig',
        'severity': 'hard_error',
        'message': 'Missing Rig Number - required for identification'
      });

    if not ticketInfo.get('well'):
      self.hardErrors.append({
        'field': 'well',
        'severity': 'hard_error',
        'message': 'Missing Well Name - required for posting'
      });

    # Warnings: Missing optional fields
    if not ticketInfo.get('customer'):
      self.warnings.append({
        'field': 'customer',
        'severity': 'warning',
        'message': 'Customer name not detected - verify manually'
      });

    if not ticketInfo.get('month'):
      self.warnings.append({
        'field': 'month',
        'severity': 'warning',
        'message': 'Month not detected - verify billing period'
      });

    if not ticketInfo.get('currency'):
      self.warnings.append({
        'field': 'currency',
        'severity': 'warning',
        'message': 'Currency not detected - defaulting to OMR'
      });

  def _validateDates(self, dates):
    """Validate date fields and sequences."""
    startDate = dates.get('start_date');
    spudDate = dates.get('spud_date');
    releaseDate = dates.get('release_date');

    # Hard Errors: Invalid date sequences
    if startDate and releaseDate:
      try:
        start = datetime.strptime(startDate, config.DATE_FORMAT_ISO);
        release = datetime.strptime(releaseDate, config.DATE_FORMAT_ISO);
        if release < start:
          self.hardErrors.append({
            'field': 'dates',
            'severity': 'hard_error',
            'message': f'Release date ({releaseDate}) is before Start date ({startDate})'
          });
      except:
        pass;

    if startDate and spudDate:
      try:
        start = datetime.strptime(startDate, config.DATE_FORMAT_ISO);
        spud = datetime.strptime(spudDate, config.DATE_FORMAT_ISO);
        if spud < start:
          self.hardErrors.append({
            'field': 'dates',
            'severity': 'hard_error',
            'message': f'Spud date ({spudDate}) is before Start date ({startDate})'
          });
      except:
        pass;

    # Warnings: Missing optional dates
    if not spudDate:
      self.warnings.append({
        'field': 'spud_date',
        'severity': 'warning',
        'message': 'Spud date not found - inferred or missing'
      });

    if not dates.get('td'):
      self.warnings.append({
        'field': 'td',
        'severity': 'warning',
        'message': 'Total Depth (TD) not found - verify well completion'
      });

  def _validateRates(self, rates):
    """Validate rate line items."""
    if not rates or len(rates) == 0:
      self.hardErrors.append({
        'field': 'rates',
        'severity': 'hard_error',
        'message': 'No rate lines extracted - PDF may be corrupted or in unexpected format'
      });
      return;

    # Check for negative values
    for idx, rateLine in enumerate(rates):
      hours = rateLine.get('hours', 0);
      amount = rateLine.get('amount', 0);

      if hours < 0:
        self.hardErrors.append({
          'field': f'rates[{idx}].hours',
          'severity': 'hard_error',
          'message': f'Negative hours detected: {hours} on {rateLine.get("date", "unknown date")}'
        });

      if amount < 0:
        self.hardErrors.append({
          'field': f'rates[{idx}].amount',
          'severity': 'hard_error',
          'message': f'Negative amount detected: {amount} on {rateLine.get("date", "unknown date")}'
        });

      if hours > config.QC_THRESHOLDS['max_hours_per_day']:
        self.warnings.append({
          'field': f'rates[{idx}].hours',
          'severity': 'warning',
          'message': f'Hours exceed 24: {hours} on {rateLine.get("date", "unknown date")}'
        });

  def _validateNPT(self, nptSummary):
    """Validate NPT calculations."""
    abrajNPTPercent = nptSummary.get('abraj_npt_percent', 0);
    contractualNPTPercent = nptSummary.get('contractual_npt_percent', 0);

    # Warnings: Unusual NPT percentages
    if abrajNPTPercent > config.QC_THRESHOLDS['max_npt_percentage']:
      self.warnings.append({
        'field': 'npt.abraj_npt_percent',
        'severity': 'warning',
        'message': f'High Abraj NPT: {abrajNPTPercent:.1f}% - verify breakdown/repair times'
      });

    if contractualNPTPercent > config.QC_THRESHOLDS['max_npt_percentage']:
      self.warnings.append({
        'field': 'npt.contractual_npt_percent',
        'severity': 'warning',
        'message': f'High Contractual NPT: {contractualNPTPercent:.1f}% - verify rig moves'
      });

    totalNPT = abrajNPTPercent + contractualNPTPercent;
    if totalNPT > 80:
      self.warnings.append({
        'field': 'npt.total',
        'severity': 'warning',
        'message': f'Total NPT very high: {totalNPT:.1f}% - verify all classifications'
      });

  def _validateTotals(self, rates, nptSummary):
    """Validate hours sum matches total."""
    calculatedTotal = sum(r.get('hours', 0) for r in rates);
    reportedTotal = nptSummary.get('total_hours', 0);

    if abs(calculatedTotal - reportedTotal) > 0.1:  # Allow small rounding differences
      self.hardErrors.append({
        'field': 'totals',
        'severity': 'hard_error',
        'message': f'Hours sum mismatch: Calculated={calculatedTotal:.2f}, Reported={reportedTotal:.2f}'
      });

  def formatQCReport(self, qcResults):
    """
    Format QC results for display.

    @param {dict} qcResults - QC results
    @returns {str} Formatted QC report
    """
    report = [];

    if qcResults['has_hard_errors']:
      report.append('=== HARD ERRORS (Must Fix) ===');
      for error in qcResults['hard_errors']:
        report.append(f"  ❌ {error['field']}: {error['message']}");
      report.append('');

    if qcResults['has_warnings']:
      report.append('=== WARNINGS (Review Recommended) ===');
      for warning in qcResults['warnings']:
        report.append(f"  ⚠️  {warning['field']}: {warning['message']}");
      report.append('');

    if not qcResults['has_hard_errors'] and not qcResults['has_warnings']:
      report.append('✓ All QC checks passed!');

    return '\n'.join(report);

