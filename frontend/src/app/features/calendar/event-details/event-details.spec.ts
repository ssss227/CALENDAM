import { HttpErrorResponse } from '@angular/common/http';

import { proposalErrorMessage } from './event-details';

describe('proposalErrorMessage', () => {
  it('tłumaczy znany komunikat z backendu', () => {
    const error = new HttpErrorResponse({
      status: 409,
      error: { detail: 'A participant has a conflicting exam.' },
    });
    expect(proposalErrorMessage(error)).toBe('Ktoś z uczestników ma w tym czasie inny egzamin.');
  });

  it('pokazuje ogólny komunikat, gdy backend nie podał powodu', () => {
    expect(proposalErrorMessage(new HttpErrorResponse({ status: 500 }))).toBe(
      'Nie udało się zapisać zmian. Spróbuj ponownie.',
    );
  });
});
