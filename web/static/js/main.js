const socket = io();
socket.on('connect', (_msg) => {
    socket.emit('socket_connect');
    socket.on('connect_confirmation', (status) => {
        console.log(status);
    });
});

alertify.set('notifier', 'position', 'top-center');

$(document).ready(function() {
    document.getElementById('file').onchange = function () {
      let filename = this.value.split('\\');
      filename = filename[filename.length-1];
      $('#slcFileName').text(filename).removeClass('is-hidden');
      $('#submit').prop('disabled', false);
    };
})

function js_send_csrf_token(csrf_token) {
    var csrf_token = csrf_token;
    $.ajaxSetup({
        beforeSend: function(xhr, settings) {
            if (!/^(GET|HEAD|OPTIONS|TRACE)$/i.test(settings.type) && !this.crossDomain) {
                xhr.setRequestHeader("X-CSRFToken", csrf_token);
            }
        }
    });
}

function generate(event) {
    socket.emit('start_generate');
    event.target.disabled=true;
    $('#out_box').removeClass('is-hidden');
}

function show_changelog() {
    socket.emit('show_changelog');
}


socket.on('flash', (msg) => {
    alertify.notify(msg, 'custom', 4)
});


socket.on('output_reports', (reports, reports_zip)=>{
    $('#output_title').text('Created reports:');

    $('#generated_reports_count').text(reports['count_report']);

    let field = $('#reports_list ul')[0];


    let item_total = document.createElement('a');
    item_total.innerText = 'Download total report';
    item_total.target = '_blank';
    item_total.href = '/' + `download?id=${reports['xlsx_id']}`;
    field.parentElement.prepend(item_total);

    let item_break = document.createElement('br');
    field.parentElement.prepend(item_break);

    let item_all_reps = document.createElement('a');
    item_all_reps.innerText = 'Download all doc reports';
    item_all_reps.target = '_blank';
    item_all_reps.href = '/' + `download?id=${reports_zip['id']}`;
    field.parentElement.prepend(item_all_reps);

    for(rep of reports['paths']){
        let item = document.createElement('a');
        item.innerText = rep[0];
        item.target = '_blank';
        item.href = '/' + `download?id=${rep[2]}`;

        let list_item = document.createElement('li');
        list_item.appendChild(item);

        field.appendChild(list_item);
    }
});

document.addEventListener('DOMContentLoaded', () => {
  // Functions to open and close a modal
  function openModal($el) {
    $el.classList.add('is-active');
  }

  function closeModal($el) {
    $el.classList.remove('is-active');
  }

  function closeAllModals() {
    (document.querySelectorAll('.modal') || []).forEach(($modal) => {
      closeModal($modal);
    });
  }

  // Add a click event on buttons to open a specific modal
  (document.querySelectorAll('.js-modal-trigger') || []).forEach(($trigger) => {
    const modal = $trigger.dataset.target;
    const $target = document.getElementById(modal);

    $trigger.addEventListener('click', () => {
      openModal($target);
    });
  });

  // Add a click event on various child elements to close the parent modal
  (document.querySelectorAll('.modal-background, .modal-close, .modal-card-head .delete, .modal-card-foot .button') || []).forEach(($close) => {
    const $target = $close.closest('.modal');

    $close.addEventListener('click', () => {
      closeModal($target);
    });
  });

  // Add a keyboard event to close all modals
  document.addEventListener('keydown', (event) => {
    const e = event || window.event;

    if (e.keyCode === 27) { // Escape key
      closeAllModals();
    }
  });
});