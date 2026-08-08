/* ==========================================================================
   E-CELL AXIS COLLEGES - JOINING PAGE JAVASCRIPT
   Form validation and application submission handler
   ========================================================================== */

function handleJoinSubmit(e) {
  e.preventDefault();

  const name = document.getElementById('fullName').value;
  const email = document.getElementById('email').value;
  const domain = document.getElementById('domain').value;

  console.log('E-Cell Application Received:', { name, email, domain });

  // Display success modal
  const modal = document.getElementById('successModal');
  if (modal) {
    modal.classList.add('active');
  }

  // Reset form
  document.getElementById('joinForm').reset();
}

function closeSuccessModal() {
  const modal = document.getElementById('successModal');
  if (modal) {
    modal.classList.remove('active');
  }
  window.location.href = 'index.html';
}
